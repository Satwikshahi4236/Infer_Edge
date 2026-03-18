import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Configure Streamlit page
st.set_page_config(
    page_title="LLM Benchmark Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Local LLM Benchmark Dashboard")
st.markdown("Visualize the performance, cost, and quality metrics of local LLMs running via Ollama.")

@st.cache_data
def load_data(results_dir: str):
    master_csv = Path(results_dir) / "master_benchmark_results.csv"
    if not master_csv.exists():
        return None
    
    df = pd.read_csv(master_csv)
    return df

# Sidebar for configuration
st.sidebar.header("Configuration")
results_dir = st.sidebar.text_input("Results Directory", value="./results")

df = load_data(results_dir)

if df is None:
    st.warning(f"No benchmark data found at `{results_dir}/master_benchmark_results.csv`. Please run the experiment pipeline first.")
    st.info("Run the pipeline with: `python scripts/run_experiments.py`")
    st.stop()

# Overall Filters
models_available = df["model"].unique().tolist()
selected_models = st.sidebar.multiselect("Select Models", options=models_available, default=models_available)

if not selected_models:
    st.warning("Please select at least one model.")
    st.stop()

filtered_df = df[df["model"].isin(selected_models)]

# Calculate Aggregate Metrics
df_agg = filtered_df.groupby("model").agg(
    avg_tokens_per_sec=("tokens_per_second", "mean"),
    avg_latency=("total_latency_s", "mean"),
    avg_memory_mb=("rss_mb", "mean"),
    avg_quality_score=("schema_ok", lambda x: x.mean() * 100 if x.notna().any() else 0.0)
).reset_index()

# Display KPIs
st.header("Key Performance Indicators (Aggregated)")
kpi_cols = st.columns(len(selected_models))

for i, row in df_agg.iterrows():
    model_name = row["model"]
    with kpi_cols[i % len(kpi_cols)]:
        st.subheader(f"🤖 {model_name}")
        st.metric("Avg Tokens/Sec", f"{row['avg_tokens_per_sec']:.2f} t/s")
        st.metric("Avg Latency", f"{row['avg_latency']:.2f} s")
        st.metric("Avg Memory Usage", f"{row['avg_memory_mb']:.2f} MB")
        st.metric("Avg Quality Score (Schema OK)", f"{row['avg_quality_score']:.1f}%")

st.markdown("---")

# Main Charts
st.header("Comparative Analysis")

chart_cols = st.columns(2)

# Tokens per second vs model
with chart_cols[0]:
    st.subheader("Tokens / Sec vs Model")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=filtered_df, x="model", y="tokens_per_second", hue="temperature", errorbar=None, ax=ax)
    ax.set_title("Tokens per Second by Model")
    ax.set_ylabel("Tokens / Sec")
    ax.set_xlabel("Model")
    plt.xticks(rotation=15)
    st.pyplot(fig)

# Latency vs model
with chart_cols[1]:
    st.subheader("Total Latency vs Model")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=filtered_df, x="model", y="total_latency_s", hue="temperature", errorbar=None, ax=ax)
    ax.set_title("Total Latency by Model")
    ax.set_ylabel("Latency (s)")
    ax.set_xlabel("Model")
    plt.xticks(rotation=15)
    st.pyplot(fig)

chart_cols2 = st.columns(2)

# Memory Usage vs model
with chart_cols2[0]:
    st.subheader("Memory Usage vs Model")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=filtered_df, x="model", y="rss_mb", hue="temperature", errorbar=None, ax=ax)
    ax.set_title("RSS Memory by Model")
    ax.set_ylabel("Memory (MB)")
    ax.set_xlabel("Model")
    plt.xticks(rotation=15)
    st.pyplot(fig)

# Quality score vs model
with chart_cols2[1]:
    st.subheader("Quality Score vs Model")
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Calculate percentage for display
    quality_df = filtered_df.groupby(["model", "temperature"])["schema_ok"].mean().reset_index()
    quality_df["schema_ok"] = quality_df["schema_ok"] * 100
    
    sns.barplot(data=quality_df, x="model", y="schema_ok", hue="temperature", ax=ax)
    ax.set_title("Structured Output Quality by Model (%)")
    ax.set_ylabel("Valid JSON Schema (%)")
    ax.set_xlabel("Model")
    ax.set_ylim(0, 105) # Because it's a percentage
    plt.xticks(rotation=15)
    st.pyplot(fig)

st.markdown("---")
st.header("Raw Experiment Data")
with st.expander("View Raw Data"):
    st.dataframe(filtered_df)
