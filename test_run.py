#!/usr/bin/env python3
"""Quick test to identify issues with the experiment script."""

import sys
import traceback
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

try:
    logger.info("Starting test...")
    sys.path.insert(0, 'c:\\Users\\shahi\\Desktop\\project\\ollama_bench')
    
    logger.info("Importing modules...")
    from scripts.run_experiments import extract_prompts, run_benchmark, generate_dashboard_report, compute_aggregates, plot_comparisons
    from pathlib import Path
    
    logger.info("All imports successful!")
    
    # Test extract_prompts
    logger.info("Testing extract_prompts...")
    dataset_path = Path("c:\\Users\\shahi\\Desktop\\project\\benchmark_dataset.json")
    prompts = extract_prompts(dataset_path, target_count=2)
    logger.info(f"Extracted {len(prompts)} prompts")
    
    logger.info("Running small benchmark...")
    csv_file = run_benchmark(
        models=["llama3.2:3b"],
        prompts=prompts,
        temperature=0.0,
        output_csv="test_results.csv",
        base_results_dir="results",
        use_structured_outputs=False,
    )
    logger.info(f"Benchmark completed! Results at: {csv_file}")
    
except Exception as e:
    logger.error(f"ERROR: {e}", exc_info=True)
    traceback.print_exc()
    sys.exit(1)
