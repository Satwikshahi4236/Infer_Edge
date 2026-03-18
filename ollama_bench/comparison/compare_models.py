"""Script for comparing benchmark results across models and plotting charts.

The script expects a CSV file produced by `benchmarking.runner.run_benchmark`
containing rows with latency, throughput, and memory metrics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd


def compute_aggregates(df: "pd.DataFrame") -> "pd.DataFrame":
    """Compute aggregate metrics per model."""

    grouped = df.groupby("model", as_index=False).agg(
        avg_latency_s=("total_latency_s", "mean"),
        avg_tokens_per_sec=("tokens_per_second", "mean"),
        avg_rss_mb=("rss_mb", "mean"),
        avg_vms_mb=("vms_mb", "mean"),
        avg_quality_score=("quality_score", "mean"),
    )
    return grouped


def plot_comparisons(aggregates: "pd.DataFrame", output_dir: str | Path) -> Dict[str, Path]:
    """Generate comparison charts and save them to `output_dir`."""

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    paths: Dict[str, Path] = {}
    
    # If aggregates is empty, return empty paths dict
    if aggregates.empty or len(aggregates) == 0:
        return paths

    # Average latency
    try:
        plt.figure(figsize=(8, 4))
        plt.bar(aggregates["model"], aggregates["avg_latency_s"], color="steelblue")
        plt.ylabel("Average latency (s)")
        plt.title("Average latency per model")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        latency_path = out_dir / "avg_latency_per_model.png"
        plt.savefig(latency_path)
        plt.close()
        paths["latency"] = latency_path
    except Exception as e:
        print(f"Warning: Could not generate latency chart: {e}")
    
    # Average tokens/sec
    try:
        plt.figure(figsize=(8, 4))
        plt.bar(aggregates["model"], aggregates["avg_tokens_per_sec"], color="seagreen")
        plt.ylabel("Average tokens/sec")
        plt.title("Average throughput per model")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        tps_path = out_dir / "avg_tokens_per_sec_per_model.png"
        plt.savefig(tps_path)
        plt.close()
        paths["tokens_per_sec"] = tps_path
    except Exception as e:
        print(f"Warning: Could not generate throughput chart: {e}")

    # Average RSS memory
    try:
        plt.figure(figsize=(8, 4))
        plt.bar(aggregates["model"], aggregates["avg_rss_mb"], color="indianred")
        plt.ylabel("Average RSS (MB)")
        plt.title("Average memory usage per model (RSS)")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        mem_path = out_dir / "avg_rss_mb_per_model.png"
        plt.savefig(mem_path)
        plt.close()
        paths["memory_rss"] = mem_path
    except Exception as e:
        print(f"Warning: Could not generate memory chart: {e}")

    # Average Quality Score
    try:
        plt.figure(figsize=(8, 4))
        plt.bar(aggregates["model"], aggregates["avg_quality_score"], color="mediumpurple")
        plt.ylabel("Average Quality Score")
        plt.title("Average Output Quality Score per model")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        quality_path = out_dir / "avg_quality_score_per_model.png"
        plt.savefig(quality_path)
        plt.close()
        paths["quality_score"] = quality_path
    except Exception as e:
        print(f"Warning: Could not generate quality score chart: {e}")

    return paths


def main() -> None:
    """CLI entrypoint to compare benchmark CSV results."""

    import argparse

    parser = argparse.ArgumentParser(description="Compare benchmark results across models.")
    parser.add_argument(
        "--csv",
        type=str,
        required=True,
        help="Path to benchmark CSV file.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="results/plots",
        help="Directory to store generated comparison charts.",
    )

    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    aggregates = compute_aggregates(df)
    paths = plot_comparisons(aggregates, args.output_dir)

    print("Aggregated metrics:")
    print(aggregates.to_string(index=False))
    print("\nCharts written to:")
    for name, path in paths.items():
        print(f"- {name}: {path}")


if __name__ == "__main__":
    main()

