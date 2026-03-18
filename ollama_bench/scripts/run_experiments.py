"""Master experiment pipeline script to run all phases.

Phases:
1. Benchmark inference performance (tokens/sec, TTFT, total latency)
2. Enforce structured JSON outputs (temperature experiments 0 vs 0.7)
3. Model comparison study (Llama 3.2 3B, Phi-mini, Mistral 7B)
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
import matplotlib.pyplot as plt

# Add parent directory to path to import local modules
sys.path.append(str(Path(__file__).parent.parent))

from benchmarking.runner import run_benchmark
from comparison.compare_models import compute_aggregates, plot_comparisons
from models.model_manager import ModelManager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def extract_prompts(dataset_path: Path, target_count: int = 50) -> List[str]:
    """Extract prompts from the nested benchmark dataset JSON and duplicate to meet target."""
    if not dataset_path.exists():
        logger.warning(f"Dataset not found at {dataset_path}, falling back to minimal prompts.")
        return ["What is the capital of France?", "Write a Python function to reverse a string."] * (target_count // 2)

    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    prompts: List[str] = []
    if "prompts" in data:
        prompts = [item["prompt"] for item in data["prompts"]]
    elif isinstance(data, list):
        prompts = [str(item) for item in data]
    else:
        raise ValueError("Unknown dataset format")

    if not prompts:
        raise ValueError("No prompts found in the dataset")

    # Repeat prompts to reach the target count (e.g., 50)
    result: List[str] = []
    while len(result) < target_count:
        result.extend(prompts)
    
    return result[:target_count]


def generate_dashboard_report(csv_path: Path, charts_dir: Path, output_html: Path):
    """Generate a simple HTML dashboard from the aggregated data and charts."""
    df = pd.read_csv(csv_path)
    # Compute overall aggregates
    aggregates = compute_aggregates(df)
    
    # Compute temperature specific aggregates
    temp_aggregates = df.groupby(["model", "temperature"], as_index=False).agg(
        avg_latency_s=("total_latency_s", "mean"),
        avg_tokens_per_sec=("tokens_per_second", "mean"),
        avg_rss_mb=("rss_mb", "mean"),
        success_rate=("schema_ok", lambda x: x.mean() * 100 if x.notna().any() else 0.0)
    )

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>LLM Benchmark Experiment Dashboard</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 2rem; background-color: #f8f9fa; color: #333; }}
            h1, h2, h3 {{ color: #2c3e50; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 2rem; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
            .dashboard-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 1.5rem; margin-top: 1.5rem; }}
            .chart-card {{ background: #fff; border: 1px solid #e1e8ed; border-radius: 8px; padding: 1rem; text-align: center; }}
            .chart-card img {{ max-width: 100%; border-radius: 4px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 1rem; }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background-color: #f1f3f5; }}
            tr:hover {{ background-color: #f8f9fa; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🧪 LLM Benchmark Dashboard</h1>
            <p>Phase 1, 2 & 3 results: Inference Performance, Structured JSON validation, and Model Comparison.</p>
            
            <h2>Overall Model Comparison (Aggregated)</h2>
            {aggregates.to_html(classes="data", index=False, float_format=lambda x: f"{{:.2f}}".format(x))}
            
            <h2>Temperature Experiment (0.0 vs 0.7) & Structured Validation</h2>
            {temp_aggregates.to_html(classes="data", index=False, float_format=lambda x: f"{{:.2f}}".format(x))}

            <h2>Performance Charts</h2>
            <div class="dashboard-grid">
                <div class="chart-card">
                    <h3>Tokens per Second</h3>
                    <img src="{charts_dir.name}/avg_tokens_per_sec_per_model.png" alt="Tokens/sec">
                </div>
                <div class="chart-card">
                    <h3>Latency (s)</h3>
                    <img src="{charts_dir.name}/avg_latency_per_model.png" alt="Latency">
                </div>
                <div class="chart-card">
                    <h3>Memory Usage (RSS MB)</h3>
                    <img src="{charts_dir.name}/avg_rss_mb_per_model.png" alt="Memory">
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    with open(output_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    logger.info(f"Dashboard HTML generated at: {output_html}")


def main():
    parser = argparse.ArgumentParser(description="Run complete experiment pipeline.")
    parser.add_argument("--dataset", type=str, default="../benchmark_dataset.json")
    parser.add_argument("--results-dir", type=str, default="../results")
    parser.add_argument("--num-prompts", type=int, default=10)  # Reduced from 50 for faster testing
    args = parser.parse_args()

    results_dir = Path(args.results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    
    dataset_path = Path(__file__).parent / args.dataset
    if not dataset_path.exists():
        dataset_path = Path(args.dataset)

    prompts = extract_prompts(dataset_path, target_count=args.num_prompts)
    logger.info(f"Loaded {len(prompts)} prompts for the experiment.")

    # 3 models for comparison - using your available Ollama models
    models_to_test = ["llama3.2:3b", "gemma3:4b", "gemma2:9b"]
    logger.info(f"Testing models: {', '.join(models_to_test)}")
    
    experiments: List[Dict[str, Any]] = [
        {"desc": "Standard (Temp 0.0)", "temp": 0.0, "structured": False},
        {"desc": "Standard (Temp 0.7)", "temp": 0.7, "structured": False},
    ]

    all_csv_paths = []

    try:
        # Run experiments
        for exp in experiments:
            desc = str(exp["desc"])
            exp_name = desc.replace(" ", "_").replace("(", "").replace(")", "").replace(".", "_")
            output_csv = f"exp_{exp_name}.csv"
            
            logger.info(f"--- Running Experiment: {desc} ---")
            
            # We process models individually just in case one fails, we don't lose all
            try:
                csv_file = run_benchmark(
                    models=models_to_test,
                    prompts=prompts,
                    temperature=float(exp["temp"]),
                    output_csv=output_csv,
                    base_results_dir=results_dir,
                    use_structured_outputs=bool(exp["structured"]),
                )
                all_csv_paths.append(csv_file)
                logger.info(f"Saved results to {csv_file}")
            except Exception as e:
                logger.error(f"Experiment '{desc}' failed: {e}", exc_info=True)
                continue

        if not all_csv_paths:
            logger.error("No experiments completed successfully. Exiting.")
            return

        # Combine all results into a single CSV
        logger.info("Aggregating all experimental datasets...")
        dataframes = []
        for csv_file in all_csv_paths:
            try:
                df = pd.read_csv(csv_file)
                if df.empty:
                    logger.warning(f"CSV file {csv_file} is empty, skipping.")
                    continue
                dataframes.append(df)
            except Exception as e:
                logger.error(f"Failed to read CSV {csv_file}: {e}")
                continue
        
        if not dataframes:
            logger.warning("No valid data found in any CSV files.")
            return
            
        master_df = pd.concat(dataframes, ignore_index=True)
        master_csv = results_dir / "master_benchmark_results.csv"
        master_df.to_csv(master_csv, index=False)
        logger.info(f"Master CSV saved to {master_csv}")

        # Generate charts
        charts_dir = results_dir / "plots"
        logger.info("Generating comparison charts...")
        aggregates = compute_aggregates(master_df)
        if not aggregates.empty:
            paths = plot_comparisons(aggregates, charts_dir)
            logger.info(f"Generated {len(paths)} charts")
        else:
            logger.warning("No data for generating charts")

        # Generate dashboard report
        try:
            dashboard_html = results_dir / "dashboard.html"
            generate_dashboard_report(master_csv, charts_dir, dashboard_html)
        except Exception as e:
            logger.warning(f"Failed to generate dashboard report: {e}")
        
        logger.info("Pipeline complete!")
    
    except Exception as e:
        logger.error(f"Unexpected error in main pipeline: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
