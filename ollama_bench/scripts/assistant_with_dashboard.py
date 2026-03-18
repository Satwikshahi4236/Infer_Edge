"""Integrated AI Assistant with Dashboard - Streamlit Application.

Combines chat interface for AI assistant with benchmark dashboard.
Allows model selection (especially Llama) and shows comparative stats.
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
from pathlib import Path

# Configure Streamlit page
st.set_page_config(
    page_title="AI Assistant & Dashboard",
    page_icon="🤖",
    layout="wide"
)

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from assistant.pipeline import run_structured_call
from benchmarking.accurate_stats import AccurateStatsCalculator
from models.model_manager import ModelManager


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

@st.cache_data
def load_benchmark_data(results_dir: str):
    """Load benchmark results from CSV."""
    master_csv = Path(results_dir) / "master_benchmark_results.csv"
    if not master_csv.exists():
        return None
    
    df = pd.read_csv(master_csv)
    return df


def get_model_stats(df, model_name):
    """Get aggregated stats for a specific model."""
    model_df = df[df["model"] == model_name]
    if model_df.empty:
        return None
    
    stats = {
        "avg_tokens_per_sec": model_df["tokens_per_second"].mean(),
        "avg_latency_s": model_df["total_latency_s"].mean(),
        "avg_memory_mb": model_df["rss_mb"].mean(),
        "min_latency_s": model_df["total_latency_s"].min(),
        "max_latency_s": model_df["total_latency_s"].max(),
        "total_tokens_processed": model_df["total_tokens"].sum(),
        "count": len(model_df),
    }
    return stats


def get_comparison_data(df):
    """Get comparison stats for all models."""
    comparison = df.groupby("model").agg(
        avg_tokens_per_sec=("tokens_per_second", "mean"),
        avg_latency_s=("total_latency_s", "mean"),
        avg_memory_mb=("rss_mb", "mean"),
        min_latency_s=("total_latency_s", "min"),
        max_latency_s=("total_latency_s", "max"),
        count=("model", "count"),
    ).reset_index()
    
    return comparison


# ============================================================================
# PAGE LAYOUT
# ============================================================================

st.title("🤖 AI Assistant with Benchmark Dashboard")
st.markdown("Integrated interface for AI queries and model performance visualization.")

# Create tabs
tab1, tab2 = st.tabs(["💬 AI Assistant", "📊 Dashboard & Stats"])


# ============================================================================
# TAB 1: AI ASSISTANT
# ============================================================================

with tab1:
    st.header("AI Assistant - Query Interface")
    
    # Model configuration
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Configuration")
        
        # Get available models
        try:
            manager = ModelManager(base_url="http://localhost:11434")
            
            # Model selection - prioritize Llama models
            available_models = [
                "llama3.2:3b",
                "llama2:7b",
                "llama2:13b",
                "gemma2:9b",
                "gemma3:4b",
                "mistral:7b",
            ]
            
            # Filter to only models available/mentioned in data
            selected_model = st.selectbox(
                "Select Model (Llama recommended)",
                available_models,
                index=0,  # default to llama3.2:3b
                help="Choose from available models. Llama models offer good speed/quality balance."
            )
            
            temperature = st.slider(
                "Temperature (Randomness)",
                min_value=0.0,
                max_value=1.0,
                value=0.0,
                step=0.1,
                help="0.0 = deterministic, 1.0 = highly creative"
            )
            
        except Exception as e:
            st.error(f"⚠️ Could not connect to Ollama: {e}")
            st.info("Make sure Ollama is running on http://localhost:11434")
            manager = None
    
    # User query input
    st.markdown("---")
    st.subheader("Ask a Question")
    
    user_query = st.text_area(
        "Enter your question:",
        placeholder="Example: What are the key differences between machine learning and deep learning?",
        height=100
    )
    
    # Execute query
    col1, col2 = st.columns([1, 3])
    
    with col1:
        execute_btn = st.button("🔍 Get Response", type="primary")
    
    with col2:
        st.markdown("*The AI will generate a structured JSON response with validation.*")
    
    if execute_btn and user_query:
        if manager is None:
            st.error("Cannot execute: Ollama not available")
        else:
            try:
                with st.spinner(f"Generating response from {selected_model}..."):
                    validation_result, generation_result = run_structured_call(
                        manager,
                        model_name=selected_model,
                        user_query=user_query,
                        temperature=temperature,
                    )
                
                st.success("✅ Response Generated")
                
                # Display results
                result_col1, result_col2 = st.columns(2)
                
                with result_col1:
                    st.subheader("Response")
                    if validation_result.parsed:
                        st.json({
                            "status": validation_result.parsed.status,
                            "message": validation_result.parsed.message,
                            "data": validation_result.parsed.data
                        })
                    else:
                        st.warning("Validation failed - Raw response displayed:")
                        st.write(generation_result.response_text)
                
                with result_col2:
                    st.subheader("Generation Metrics")
                    st.metric("Tokens/Sec", f"{generation_result.tokens_per_second:.2f}" if generation_result.tokens_per_second else "N/A")
                    st.metric("Total Latency", f"{generation_result.timings.total_latency_s:.2f}s")
                    st.metric("Completion Tokens", generation_result.usage.completion_tokens or "N/A")
                
                # Detailed info
                with st.expander("📋 Full Details"):
                    st.write("**Validation Result:**")
                    st.write(f"Valid: {validation_result.ok}")
                    st.write(f"Attempts: {validation_result.attempts}")
                    if validation_result.error:
                        st.write(f"Error: {validation_result.error}")
                    
                    st.write("**Generation Details:**")
                    st.write(f"Model: {generation_result.model}")
                    st.write(f"Temperature: {generation_result.temperature}")
                    st.write(f"TTFT: {generation_result.timings.ttft_s}s" if generation_result.timings.ttft_s else "TTFT: N/A")
                    
            except Exception as e:
                st.error(f"Error during generation: {e}")
                import traceback
                st.write(traceback.format_exc())


# ============================================================================
# TAB 2: DASHBOARD & STATS
# ============================================================================

with tab2:
    st.header("📊 Model Performance Dashboard")
    
    # Configure results directory
    col1, col2 = st.columns([2, 1])
    with col1:
        results_dir = st.text_input("Results Directory", value="./results")
    
    # Load data
    df = load_benchmark_data(results_dir)
    
    if df is None:
        st.warning(f"No benchmark data found at `{results_dir}/master_benchmark_results.csv`")
        st.info("Run: `python scripts/run_experiments.py`")
    else:
        # Get available models
        available_models = sorted(df["model"].unique().tolist())
        
        # Sidebar filters
        st.sidebar.subheader("📋 Filters")
        
        selected_models = st.sidebar.multiselect(
            "Select Models to Compare",
            options=available_models,
            default=available_models,
            help="Choose models to display"
        )
        
        if not selected_models:
            st.warning("Please select at least one model")
        else:
            filtered_df = df[df["model"].isin(selected_models)]
            
            # ====== LLAMA HIGHLIGHT SECTION ======
            llama_models = [m for m in selected_models if "llama" in m.lower()]
            
            if llama_models:
                st.markdown("---")
                st.subheader("🦙 Llama Model Highlights")
                
                num_cols = min(len(llama_models), 3)
                llama_cols = st.columns(num_cols)
                # Ensure it's always iterable as a tuple
                if not isinstance(llama_cols, (list, tuple)):
                    llama_cols = (llama_cols,)
                
                for idx, llama_model in enumerate(llama_models):
                    stats = get_model_stats(df, llama_model)
                    if stats:
                        col = llama_cols[idx % len(llama_cols)]
                        with col:
                            st.metric("Model", llama_model)
                            st.metric(
                                "Avg Tokens/Sec",
                                f"{stats['avg_tokens_per_sec']:.2f} t/s",
                                help="Higher is better"
                            )
                            st.metric(
                                "Avg Latency",
                                f"{stats['avg_latency_s']:.2f}s",
                                help="Lower is better"
                            )
                            st.metric(
                                "Avg Memory",
                                f"{stats['avg_memory_mb']:.1f} MB"
                            )
            
            st.markdown("---")
            st.subheader("📈 Comparative Analysis")
            
            # Calculate aggregate metrics
            comp_data = get_comparison_data(filtered_df)
            
            # Display comparison table
            st.write("**Overall Model Comparison (Aggregated)**")
            
            # Format display
            display_df = comp_data.copy()
            display_df = display_df.round({
                "avg_tokens_per_sec": 2,
                "avg_latency_s": 2,
                "avg_memory_mb": 1,
                "min_latency_s": 2,
                "max_latency_s": 2,
            })
            
            st.dataframe(display_df, use_container_width=True)
            
            # Charts
            st.markdown("---")
            st.subheader("📊 Performance Charts")
            
            chart_col1, chart_col2 = st.columns(2)
            
            # Tokens per second chart
            with chart_col1:
                st.write("**Tokens per Second by Model**")
                fig, ax = plt.subplots(figsize=(10, 5))
                
                # Color Llama models differently
                colors = [
                    '#FF6B6B' if 'llama' in model.lower() else '#4ECDC4'
                    for model in comp_data['model']
                ]
                
                bars = ax.bar(comp_data['model'], comp_data['avg_tokens_per_sec'], color=colors)
                ax.set_ylabel('Tokens/Sec')
                ax.set_xlabel('Model')
                ax.set_title('Throughput Comparison (Higher is Better)')
                plt.xticks(rotation=45, ha='right')
                
                # Add value labels on bars
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:.2f}',
                           ha='center', va='bottom', fontsize=9)
                
                plt.tight_layout()
                st.pyplot(fig)
            
            # Latency chart
            with chart_col2:
                st.write("**Average Latency by Model**")
                fig, ax = plt.subplots(figsize=(10, 5))
                
                colors = [
                    '#FF6B6B' if 'llama' in model.lower() else '#4ECDC4'
                    for model in comp_data['model']
                ]
                
                bars = ax.bar(comp_data['model'], comp_data['avg_latency_s'], color=colors)
                ax.set_ylabel('Latency (seconds)')
                ax.set_xlabel('Model')
                ax.set_title('Response Time Comparison (Lower is Better)')
                plt.xticks(rotation=45, ha='right')
                
                # Add value labels on bars
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:.2f}s',
                           ha='center', va='bottom', fontsize=9)
                
                plt.tight_layout()
                st.pyplot(fig)
            
            # Memory usage chart
            st.write("**Memory Usage by Model**")
            fig, ax = plt.subplots(figsize=(12, 5))
            
            colors = [
                '#FF6B6B' if 'llama' in model.lower() else '#4ECDC4'
                for model in comp_data['model']
            ]
            
            bars = ax.bar(comp_data['model'], comp_data['avg_memory_mb'], color=colors)
            ax.set_ylabel('Memory (MB)')
            ax.set_xlabel('Model')
            ax.set_title('Memory Footprint Comparison')
            plt.xticks(rotation=45, ha='right')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}MB',
                       ha='center', va='bottom', fontsize=9)
            
            plt.tight_layout()
            st.pyplot(fig)
            
            # Temperature experiment analysis
            st.markdown("---")
            st.subheader("🌡️ Temperature Impact Analysis")
            
            if "temperature" in filtered_df.columns:
                temp_analysis = filtered_df.groupby(["model", "temperature"]).agg({
                    "tokens_per_second": "mean",
                    "total_latency_s": "mean",
                    "rss_mb": "mean",
                }).reset_index().round(2)
                
                st.write("**Performance at Different Temperatures**")
                st.dataframe(temp_analysis, use_container_width=True)
                
                # Visualization
                fig, axes = plt.subplots(1, 2, figsize=(14, 5))
                
                # Tokens per sec by temperature
                for model in filtered_df["model"].unique():
                    model_data = temp_analysis[temp_analysis["model"] == model]
                    color = '#FF6B6B' if 'llama' in model.lower() else '#4ECDC4'
                    axes[0].plot(model_data["temperature"], model_data["tokens_per_second"],
                               marker='o', label=model, color=color, linewidth=2)
                
                axes[0].set_xlabel("Temperature")
                axes[0].set_ylabel("Tokens/Sec")
                axes[0].set_title("Throughput vs Temperature")
                axes[0].legend()
                axes[0].grid(True, alpha=0.3)
                
                # Latency by temperature
                for model in filtered_df["model"].unique():
                    model_data = temp_analysis[temp_analysis["model"] == model]
                    color = '#FF6B6B' if 'llama' in model.lower() else '#4ECDC4'
                    axes[1].plot(model_data["temperature"], model_data["total_latency_s"],
                               marker='o', label=model, color=color, linewidth=2)
                
                axes[1].set_xlabel("Temperature")
                axes[1].set_ylabel("Latency (seconds)")
                axes[1].set_title("Response Time vs Temperature")
                axes[1].legend()
                axes[1].grid(True, alpha=0.3)
                
                plt.tight_layout()
                st.pyplot(fig)
            
            # Key insights
            st.markdown("---")
            st.subheader("💡 Key Insights")
            
            if llama_models:
                llama_model = llama_models[0]
                llama_stats = get_model_stats(df, llama_model)
                other_models = [m for m in available_models if m not in llama_models and m in selected_models]
                
                if other_models and llama_stats:
                    other_avg_latency = df[df["model"].isin(other_models)]["total_latency_s"].mean()
                    other_avg_tokens = df[df["model"].isin(other_models)]["tokens_per_second"].mean()
                    
                    latency_diff = ((other_avg_latency - llama_stats["avg_latency_s"]) / other_avg_latency * 100)
                    tokens_diff = ((llama_stats["avg_tokens_per_sec"] - other_avg_tokens) / other_avg_tokens * 100)
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.info(
                            f"🦙 **{llama_model}** is **{abs(latency_diff):.1f}%** "
                            f"{'faster' if latency_diff > 0 else 'slower'} than average"
                        )
                    
                    with col2:
                        st.success(
                            f"✨ Throughput advantage: **{tokens_diff:+.1f}%**"
                        )
                    
                    with col3:
                        if llama_stats["avg_memory_mb"] < 150:
                            st.warning(f"💾 Efficient: {llama_stats['avg_memory_mb']:.1f}MB")
                        else:
                            st.info(f"🔋 Memory: {llama_stats['avg_memory_mb']:.1f}MB")


# ============================================================================
# SIDEBAR INFO
# ============================================================================

st.sidebar.markdown("---")
st.sidebar.markdown("### ℹ️ About")
st.sidebar.markdown(
    "**AI Assistant with Dashboard**  \n"
    "Integrated interface combining:  \n"
    "- Structured JSON assistant  \n"
    "- Real-time model queries  \n"
    "- Benchmark performance metrics  \n"
    "- Comparative analysis  \n\n"
    "**Powered by**: Ollama + Streamlit"
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Legend**:  \n"
    "🔴 Red bars = Llama models  \n"
    "🔵 Teal bars = Other models"
)
