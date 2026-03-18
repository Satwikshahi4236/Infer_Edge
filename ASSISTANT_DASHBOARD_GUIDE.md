# 🤖 AI Assistant + Dashboard Integration Guide

## Overview

The integrated AI Assistant with Dashboard provides a unified interface for:
- **Chat with LLMs** - Query any model including Llama variants
- **Real-time metrics** - See generation performance metrics
- **Benchmark comparison** - Compare models with accurate statistics
- **Visual analytics** - Charts and graphs for performance comparison

## Features

### 📱 Assistant Tab
- **Model Selection**: Choose from available models (Llama optimized)
- **Temperature Control**: Adjust randomness (0.0 = deterministic, 1.0 = creative)
- **Structured Output**: JSON-validated responses
- **Performance Metrics**: View tokens/sec, latency, token counts
- **Error Handling**: Graceful fallbacks when Ollama unavailable

### 📊 Dashboard Tab
- **Model Comparison**: Aggregate stats for all models
- **Llama Highlights**: Red-highlighted cards comparing Llama stats
- **Performance Charts**: 
  - Tokens/sec by model
  - Latency by model
  - Memory usage by model
- **Temperature Analysis**: See impact of temperature on performance
- **Detailed Rankings**: Best performers by throughput, latency, memory
- **Accurate Statistics**: Min, max, avg, std deviation for each metric

## Quick Start

### Prerequisites
```bash
# Install dependencies
pip install streamlit pandas matplotlib seaborn

# Ensure Ollama is running
ollama serve  # in another terminal
```

### Run the Application
```bash
# Navigate to project directory
cd c:\Users\shahi\Desktop\Project

# Activate virtual environment (if using venv)
.\.venv\Scripts\Activate.ps1

# Run the integrated app
streamlit run ollama_bench/scripts/assistant_with_dashboard.py
```

The app will open at `http://localhost:8501` in your browser.

## Using the Assistant Tab

### Step 1: Configure Model
1. Select a model from dropdown (defaults to `llama3.2:3b`)
2. Adjust temperature slider as desired
3. Choose between deterministic (0.0) or creative (1.0) responses

### Step 2: Ask a Question
Enter your query in the text area. Examples:
- "What is machine learning?"
- "Solve: 2x + 5 = 13"
- "Explain quantum computing"

### Step 3: View Results
The response includes:
- **JSON Response**: Structured output from the model
- **Generation Metrics**: Performance data
  - `Tokens/Sec`: Throughput
  - `Latency`: Response time
  - `Completion Tokens`: Response length
- **Full Details**: Expandable section with all metadata

## Using the Dashboard Tab

### Selecting Models
Use "Select Models to Compare" in sidebar to:
- Filter which models to display
- Compare specific models
- View cross-model analysis

### Understanding the Charts

#### Tokens per Second (Higher = Better)
- Shows throughput capability
- Llama models highlighted in red
- Indicates response speed

#### Latency (Lower = Better)
- Response time in seconds
- Includes full generation time
- Critical for user experience

#### Memory Usage
- RAM consumption (MB)
- Shows resource efficiency
- Important for constrained environments

### Temperature Impact
The temperature analysis shows how performance changes with randomness:
- **Temperature 0.0**: Deterministic, consistent responses
- **Temperature 0.7**: More creative, diverse responses
- Look for trade-offs between consistency and variety

### Key Insights Section
Automatically calculated when Llama models are selected:
- Speed advantage vs other models (%)
- Throughput advantage (%)
- Memory efficiency status

## Understanding the Statistics

### Terms Explained

#### Throughput (Tokens/Sec)
```
Tokens/Sec = Completion Tokens / Total Generation Time
```
Higher is better. Indicates how fast the model generates text.

#### Latency (Total Latency)
```
Total Latency = Time from prompt submission to completion
```
Measured in seconds. Lower is better. Includes all overhead.

#### TTFT (Time-to-First-Token)
First token latency. Indicates model responsiveness.

#### Memory (RSS MB)
Resident Set Size - actual RAM used by process. Lower is better for efficiency.

#### Schema Success Rate
Percentage of times structured JSON validation succeeded.

### Comparing Models

When comparing two models, the dashboard shows:
- **Percentage differences**: Relative performance
- **Absolute differences**: Raw metric differences
- **Winners**: Which model performs better in each category

Example:
```
llama3.2:3b is 45% faster than average
- 38.59 tokens/sec vs 26.82 tokens/sec
- Throughput advantage: +43.9%
- Memory efficient: 127.4 MB
```

## Accurate Statistics Explained

The `AccurateStatsCalculator` provides:

### Per-Model Statistics
- **Mean (avg)**: Average value across all runs
- **Std Dev (std)**: Standard deviation (consistency)
- **Min/Max range**: Best/worst case values
- **Count**: Number of runs measured

### Comparison Results
- **Relative difference (%)**: Performance ratio
- **Absolute difference**: Raw metric gap
- **Statistical winner**: Which model wins each metric

### Ranking
Three ranking systems available:
1. **Throughput Ranking**: Fastest models
2. **Latency Ranking**: Most responsive models
3. **Memory Ranking**: Most efficient models

## Advanced Usage

### Running Example Analysis
```bash
# Analyze stats without the web interface
python example_integrated_stats.py
```

Output includes:
- Llama performance summary
- Ranked model comparisons
- Detailed statistics per model
- Head-to-head comparisons

### Accessing Stats Programmatically
```python
import pandas as pd
from benchmarking.accurate_stats import AccurateStatsCalculator

# Load data
df = pd.read_csv("results/master_benchmark_results.csv")

# Create calculator
calc = AccurateStatsCalculator(df)

# Get Llama stats
llama_stats = calc.get_model_stats("llama3.2:3b")
print(llama_stats.to_dict())

# Compare models
comparison = calc.compare_models("llama3.2:3b", "gemma3:4b")
print(comparison.summary())

# Get rankings
throughput_ranking = calc.rank_models_by_throughput()
latency_ranking = calc.rank_models_by_latency()
```

## Troubleshooting

### "Could not connect to Ollama"
- Ensure Ollama is running: `ollama serve`
- Check default URL is correct: `http://localhost:11434`
- Verify model is pulled: `ollama pull llama3.2:3b`

### "No benchmark data found"
- Ensure you've run experiments: `python scripts/run_experiments.py`
- Check results are in `./results/master_benchmark_results.csv`
- Verify CSV is not empty

### Charts not displaying
- Ensure matplotlib and seaborn are installed
- Check for NaN values in data (handled automatically)
- Look at browser console for errors

### Model not responding
- Check model is pulled and available
- Try a simpler query
- Check system resources (CPU, RAM)
- Look at Ollama logs for errors

## Performance Optimization

### For Faster Responses
1. Use smaller models (llama3.2:3b instead of llama2:13b)
2. Set temperature to 0.0 (deterministic)
3. Reduce expected response length

### For Better Quality
1. Use larger models when possible
2. Increase temperature slightly (0.3-0.5)
3. Use clearer, more specific prompts

### For Lower Memory
1. llama3.2:3b - ~127 MB
2. gemma3:4b - ~127 MB
3. Avoid gemma2:9b in memory-constrained environments

## Data Files Reference

- **CSV Data**: `results/master_benchmark_results.csv`
  - Contains all benchmark runs
  - Columns: model, prompt, temperature, metrics, tokens, memory
  
- **Dashboard Code**: `ollama_bench/scripts/assistant_with_dashboard.py`
  - Streamlit web interface
  - Both tabs implemented here

- **Stats Module**: `ollama_bench/benchmarking/accurate_stats.py`
  - Stats calculation
  - Model comparison logic
  - Ranking algorithms

- **Example Script**: `example_integrated_stats.py`
  - Shows programmatic usage
  - Demonstrates all features
  - Run for console output

## Integration Architecture

```
User
  ↓
Streamlit App (assistant_with_dashboard.py)
  ├─ Tab 1: Assistant
  │   ├→ Model Selection
  │   ├→ Query Input
  │   └→ run_structured_call()
  │        └→ ModelManager → Ollama
  │
  └─ Tab 2: Dashboard
      ├→ Load CSV data
      ├→ AccurateStatsCalculator
      │   ├─ get_model_stats()
      │   ├─ compare_models()
      │   └─ rank_models_*()
      └→ Charts & Visualizations
```

## Next Steps

1. **Run the app**: Start with the Quick Start section
2. **Try queries**: Use Assistant tab to interact with models
3. **Analyze stats**: View Dashboard tab to compare performance
4. **Programmatic access**: Use `AccurateStatsCalculator` in your code
5. **Extend**: Customize prompts or add new models

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Run `example_integrated_stats.py` for diagnostics
3. Review benchmark CSV data for raw metrics
4. Check Ollama logs for model-specific issues

---

**Version**: 1.0  
**Last Updated**: March 2026  
**Compatible with**: Streamlit 1.20+, Ollama 0.1.x+
