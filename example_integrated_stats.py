"""Example script showing how to use the integrated AI Assistant + Dashboard."""

import pandas as pd
import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "ollama_bench"))

from benchmarking.accurate_stats import AccurateStatsCalculator


def main():
    """Demonstrate the stats calculation and comparison functionality."""
    
    # Load benchmark data
    results_dir = project_root / "results"
    csv_file = results_dir / "master_benchmark_results.csv"
    
    if not csv_file.exists():
        print(f"❌ No benchmark data found at {csv_file}")
        print("Run: python scripts/run_experiments.py")
        return
    
    print("📊 Loading benchmark data...")
    df = pd.read_csv(csv_file)
    print(f"✅ Loaded {len(df)} benchmark records\n")
    
    # Create stats calculator
    calculator = AccurateStatsCalculator(df)
    
    # Get Llama performance summary
    print(calculator.get_llama_performance_summary())
    
    # Rank models by different metrics
    print("\n" + "="*60)
    print("🏆 MODEL RANKINGS")
    print("="*60)
    
    print("\n📈 **Ranking by Throughput (Tokens/Sec - Higher is Better)**")
    ranked_throughput = calculator.rank_models_by_throughput()
    for rank, (model, throughput) in enumerate(ranked_throughput, 1):
        print(f"{rank}. {model:20s} → {throughput:7.2f} t/s")
    
    print("\n⏱️  **Ranking by Latency (Lower is Better)**")
    ranked_latency = calculator.rank_models_by_latency()
    for rank, (model, latency) in enumerate(ranked_latency, 1):
        print(f"{rank}. {model:20s} → {latency:7.2f}s")
    
    print("\n💾 **Ranking by Memory Usage (Lower is Better)**")
    ranked_memory = calculator.rank_models_by_memory()
    for rank, (model, memory) in enumerate(ranked_memory, 1):
        print(f"{rank}. {model:20s} → {memory:7.1f} MB")
    
    # Get detailed stats for each model
    print("\n" + "="*60)
    print("📋 DETAILED STATISTICS")
    print("="*60)
    
    stats_dict = calculator.get_all_models_stats()
    for model_name in sorted(stats_dict.keys()):
        stats = stats_dict[model_name]
        print(f"\n🤖 **{model_name}**")
        for key, value in stats.to_dict().items():
            print(f"   {key:.<30} {value:>15}")
    
    # Compare specific models
    print("\n" + "="*60)
    print("🔄 MODEL COMPARISONS")
    print("="*60)
    
    available_models = sorted(df["model"].unique().tolist())
    
    if len(available_models) >= 2:
        # Compare first model with others
        for model_a in available_models[:1]:
            for model_b in available_models:
                if model_a != model_b:
                    comparison = calculator.compare_models(model_a, model_b)
                    if comparison:
                        print(f"\n{comparison.summary()}\n")
    
    # Run Streamlit app instructions
    print("\n" + "="*60)
    print("🚀 HOW TO RUN THE INTERACTIVE DASHBOARD")
    print("="*60)
    print("\nRun the integrated AI Assistant + Dashboard with:")
    print("  streamlit run ollama_bench/scripts/assistant_with_dashboard.py")
    print("\nFeatures:")
    print("  • Tab 1: AI Assistant - Chat with your chosen Llama model")
    print("  • Tab 2: Dashboard - See performance stats and comparisons")
    print("           - Llama models highlighted in red")
    print("           - Temperature impact analysis")
    print("           - Accurate benchmark statistics")


if __name__ == "__main__":
    main()
