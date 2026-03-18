"""Benchmark runner for evaluating multiple Ollama models.

This module exposes `run_benchmark`, which:
- iterates over a list of models and prompts
- calls `ModelManager` to generate responses
- measures TTFT and total latency
- computes tokens/sec
- captures basic memory usage
- writes all results into a CSV file
"""

from __future__ import annotations

import logging
from dataclasses import asdict
from pathlib import Path
from typing import Iterable, List, Sequence

import httpx

from models.model_manager import ModelManager
from assistant.pipeline import run_structured_call
from assistant.schema import AssistantResponse
from benchmarking.metrics import BenchmarkRecord, capture_memory_snapshot
from results.logger import ensure_results_dir, write_records_to_csv

logger = logging.getLogger(__name__)


def run_benchmark(
    *,
    models: Sequence[str],
    prompts: Iterable[str],
    temperature: float,
    output_csv: str | Path,
    base_results_dir: str | Path = "results",
    ollama_base_url: str = "http://localhost:11434",
    use_structured_outputs: bool = False,
) -> Path:
    """Run a simple benchmark across models and prompts and write results to CSV.

Returns the path to the CSV file.
"""

    results_dir = ensure_results_dir(base_results_dir)
    csv_path = Path(output_csv)
    if not csv_path.is_absolute():
        csv_path = results_dir / csv_path

    manager = ModelManager(base_url=ollama_base_url)
    records: List[BenchmarkRecord] = []
    available_models: List[str] = []

    try:
        # First, check which models are available
        for model in models:
            load_result = manager.load_model(model)
            if load_result.get("ok"):
                available_models.append(model)
                logger.info(f"Model {model} loaded successfully")
            else:
                logger.warning(f"Failed to load model {model}: {load_result.get('status_code')} error. Skipping this model.")
        
        if not available_models:
            logger.warning("No models were successfully loaded. Check Ollama server and model availability.")
            # Return empty CSV
            csv_file = write_records_to_csv(
                (asdict(r) for r in records),
                csv_path=csv_path,
            )
            return csv_file
        
        # Run benchmarks on available models
        prompts_list = list(prompts)
        for model in available_models:
            for prompt in prompts_list:
                try:
                    snapshot = capture_memory_snapshot()

                    if use_structured_outputs:
                        validation, gen_result = run_structured_call(
                            manager,
                            model_name=model,
                            user_query=prompt,
                            temperature=temperature,
                            schema_model=AssistantResponse,
                        )
                        schema_ok = validation.ok
                        validation_error = None if validation.ok else (
                            str(validation.error) if validation.error else "unknown_error"
                        )
                        # Optional: derive a numeric quality score from the structured payload, if present.
                        quality_score = None
                        if validation.parsed and isinstance(
                            getattr(validation.parsed, "data", None), dict
                        ):
                            maybe_score = validation.parsed.data.get("quality_score")  # type: ignore[assignment]
                            if isinstance(maybe_score, (int, float)):
                                quality_score = float(maybe_score)
                    else:
                        gen_result = manager.send_prompt(
                            model=model,
                            prompt=prompt,
                            temperature=temperature,
                            stream=False,
                        )
                        schema_ok = None
                        validation_error = None
                        quality_score = None

                    record = BenchmarkRecord.from_result(
                        gen_result,
                        snapshot=snapshot,
                        schema_ok=schema_ok,
                        validation_error=validation_error,
                        quality_score=quality_score,
                    )
                    records.append(record)
                except httpx.HTTPStatusError as e:
                    logger.error(f"HTTP error for model {model}, prompt '{prompt[:50]}...': {e.response.status_code}. Skipping this prompt.")
                    continue
                except Exception as e:
                    logger.error(f"Unexpected error for model {model}, prompt '{prompt[:50]}...': {e}. Skipping this prompt.")
                    continue
    finally:
        manager.close()

    csv_file = write_records_to_csv(
        (asdict(r) for r in records),
        csv_path=csv_path,
    )
    return csv_file


def main() -> None:
    """CLI entrypoint for ad-hoc benchmarking.

Example:
    python -m benchmarking.runner --models llama3.2:3b phi:mini --prompts-file data/prompts.txt
"""

    import argparse

    parser = argparse.ArgumentParser(description="Run a simple Ollama benchmark.")
    parser.add_argument("--models", nargs="+", required=True, help="Model names to benchmark.")
    parser.add_argument(
        "--prompts-file",
        type=str,
        required=True,
        help="Path to a text file containing one prompt per line.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Sampling temperature to use for all models.",
    )
    parser.add_argument(
        "--structured",
        action="store_true",
        help="If set, enforce JSON schema outputs via Pydantic with single retry.",
    )
    parser.add_argument(
        "--output-csv",
        type=str,
        default="benchmark_results.csv",
        help="Relative path under results/ at which to write the CSV.",
    )
    parser.add_argument(
        "--ollama-base-url",
        type=str,
        default="http://localhost:11434",
        help="Base URL of the Ollama server.",
    )

    args = parser.parse_args()

    from benchmarking.prompt_loader import load_prompts

    prompts = load_prompts(args.prompts_file)
    csv_file = run_benchmark(
        models=args.models,
        prompts=prompts,
        temperature=args.temperature,
        output_csv=args.output_csv,
        ollama_base_url=args.ollama_base_url,
        use_structured_outputs=bool(args.structured),
    )
    print(f"Benchmark complete. Results saved to: {csv_file}")


if __name__ == "__main__":
    main()

