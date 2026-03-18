# Infer Edge - AI Assistant with Integrated Benchmark Dashboard

A modern **Streamlit-powered web application** that combines a conversational AI assistant with real-time benchmark analytics. Features intelligent model selection (with Llama 3.2 as the primary model), accurate performance statistics, and interactive comparative analysis of multiple language models running locally via Ollama.

## 🎯 Key Features

### AI Assistant Tab
- **Intelligent Model Selection**: Dropdown menu to switch between available models
  - Default: Llama 3.2 (3B) - optimized for edge inference
  - Alternative models: Gemma 3 (4B), Gemma 2 (9B)
- **Temperature Control**: Slider (0.0-1.0) to adjust response creativity
  - 0.0: Deterministic, fact-based responses
  - 0.7: Balanced creativity and consistency
- **Real-time Inference**: Stream responses directly from Ollama
- **Interactive Chat Interface**: Clean, responsive conversation experience

### Dashboard & Analytics Tab
- **Llama Model Highlights**: Key performance metrics displayed prominently
  - Throughput: Tokens per second (with ±std deviation)
  - Latency: Response time in seconds
  - Memory Usage: Peak memory consumption
- **Comparative Analysis**:
  - Head-to-head performance table
  - Performance advantage calculations
  - Ranking of models by different metrics (throughput, latency, efficiency)
- **Data Visualizations**:
  - **Throughput Comparison**: Bar chart showing tokens/sec by model
  - **Latency Analysis**: Response time comparison
  - **Memory Profile**: RAM usage across models
  - **Temperature Impact**: How temperature affects performance and latency
- **Accurate Statistics**: Verified calculations from real benchmark data
  - Mean, standard deviation, min/max for all metrics
  - Multi-run aggregation with 30 benchmark samples
  - Color-coded visualization (Red=Llama, Teal=Others)

## 📊 Performance Metrics

### Llama 3.2 (3B) - Benchmark Results
| Metric | Value | Rank |
|--------|-------|------|
| **Throughput** | 38.59 ± 14.43 t/s | 🥇 #1 |
| **Latency** | 4.61 ± 2.86 sec | 🥇 #1 |
| **Memory** | 127.4 ± 0.2 MB | - |

> **Why Llama?** Best balance of speed, accuracy, and resource efficiency for edge deployment. Optimal for real-time applications.

## 📁 Project Structure

```
Project/
├── ollama_bench/                          # Main package
│   ├── scripts/
│   │   ├── assistant_with_dashboard.py   # Main Streamlit app (600 lines)
│   │   ├── run_experiments.py            # Benchmark runner
│   │   └── dashboard.py                  # Dashboard utilities
│   ├── benchmarking/
│   │   ├── runner.py                    # Experiment orchestration
│   │   ├── metrics.py                   # Metric collection
│   │   ├── prompt_loader.py             # Prompt management
│   │   └── accurate_stats.py            # Statistics calculator (450 lines)
│   ├── assistant/
│   │   ├── pipeline.py                  # Request/response pipeline
│   │   ├── schema.py                    # Pydantic models
│   │   ├── validator.py                 # Response validation
│   │   └── retry_logic.py               # Resilience patterns
│   ├── models/
│   │   └── model_manager.py             # Model lifecycle
│   ├── results/
│   │   └── logger.py                    # Result logging
│   ├── comparison/
│   │   └── compare_models.py            # Model comparisons
│   ├── config/                          # Configuration
│   ├── requirements.txt                 # Python dependencies
│   └── pyproject.toml                   # Project metadata
├── results/                             # Output directory
│   ├── dashboard.html                   # Interactive dashboard (static)
│   ├── master_benchmark_results.csv     # Aggregated results
│   ├── exp_Standard_Temp_*.csv          # Temperature experiments
│   └── plots/                           # Generated visualizations
├── benchmark_dataset.json               # 30 benchmark samples
├── prompts.json                         # Prompt templates
├── run_full_experiment.py               # Full experiment runner
├── test_run.py                          # Quick test script
├── example_integrated_stats.py          # Statistics demo
├── list_models.py                       # Model discovery utility
├── run_assistant_dashboard.bat          # Windows launcher
├── run_assistant_dashboard.ps1          # PowerShell launcher
├── START_HERE.md                        # 2-minute orientation
├── QUICK_START.md                       # Setup guide
├── ASSISTANT_DASHBOARD_GUIDE.md         # Complete feature manual
├── UI_REFERENCE_GUIDE.md                # Visual reference
├── DOCUMENTATION_INDEX.md               # Doc navigation
└── README.md                            # This file
```

## 🚀 Quick Start

### Prerequisites
- **Python**: 3.8 or higher
- **Ollama**: Installed and running locally
- **Models**: At least one model pulled into Ollama (e.g., `ollama pull llama2`)

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/Satwikshahi4236/Infer_Edge.git
cd Project
```

2. **Create virtual environment**:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r ollama_bench/requirements.txt
```

4. **Verify Ollama is running**:
```bash
# In a new terminal, start Ollama
ollama serve

# In another terminal, pull required models
ollama pull llama2
ollama pull gemma2
ollama pull gemma
```

5. **Launch the application**:

**Option A: Direct Python**
```bash
streamlit run ollama_bench/scripts/assistant_with_dashboard.py
```

**Option B: Windows Batch Script**
```bash
run_assistant_dashboard.bat
```

**Option C: PowerShell Script**
```powershell
.\run_assistant_dashboard.ps1
```

The app will open at: **http://localhost:8501**

## 💡 How to Use

### Using the AI Assistant

1. **Select a Model**: Use the dropdown to choose between available models
   - Llama 3.2 (3B) recommended for best performance
2. **Adjust Temperature**: Slider from 0 (deterministic) to 1 (creative)
3. **Enter Your Query**: Type your question or prompt
4. **View Response**: Real-time streaming response from the model

### Viewing the Dashboard

1. **Go to Dashboard Tab**: Click the "Dashboard & Stats" tab
2. **Llama Highlights**: See key performance metrics in colored cards
3. **Comparison Table**: View all models' stats side-by-side
4. **Charts**: Analyze throughput, latency, memory, and temperature impact
5. **Rankings**: Find which models rank best for different use cases

### Running Benchmarks

```bash
# Run full experiment suite
python run_full_experiment.py

# Quick test with sample data
python test_run.py

# View statistics from benchmark data
python example_integrated_stats.py

# List available models in Ollama
python list_models.py
```

## 🔧 Configuration

### Temperature Settings
- **0.0**: Deterministic output - best for classification and reasoning
- **0.3-0.5**: Balanced - suitable for most tasks
- **0.7**: Moderate creativity - good for brainstorming
- **1.0**: Maximum randomness - creative writing

### Available Models
Ensure models are pulled in Ollama:
```bash
ollama pull llama2          # Llama 2 (7B)
ollama pull llama3.2:3b    # Llama 3.2 (3B) - RECOMMENDED
ollama pull gemma2         # Gemma 2
ollama pull gemma          # Gemma 3
ollama pull mistral        # Mistral (7B)
```

### Customizing the Dashboard

Edit [ollama_bench/scripts/assistant_with_dashboard.py](ollama_bench/scripts/assistant_with_dashboard.py):
- **Lines 1-60**: Import statements and cache configuration
- **Lines 70-120**: Model and data loading functions
- **Lines 130-180**: Streamlit page setup and sidebar
- **Lines 200-300**: Tab 1 (Chat Assistant) logic
- **Lines 300-500**: Tab 2 (Dashboard & Stats) logic

## 📈 Understanding the Statistics

### Key Metrics Explained

| Metric | Definition | Usage |
|--------|-----------|-------|
| **Throughput (t/s)** | Tokens generated per second | Higher is better; indicates speed |
| **Latency (sec)** | Time to generate response | Lower is better; indicates responsiveness |
| **Memory (MB)** | Peak memory during inference | Lower is better; indicates efficiency |
| **Std Dev** | Standard deviation across runs | Lower is better; indicates stability |

### Benchmark Data Source
- **30 benchmark samples** from `benchmark_dataset.json`
- **3 models**: Llama 3.2 (3B), Gemma 3 (4B), Gemma 2 (9B)
- **2 temperatures**: 0.0 (deterministic) and 0.7 (creative)
- **Accurate aggregation**: Mean, std, min, max per model/temperature

## 🐛 Troubleshooting

### "Connection refused" when starting app
```bash
# Ensure Ollama is running in a separate terminal
ollama serve
```

### Models not loading
```bash
# Check available models
ollama list

# Pull missing model
ollama pull llama2
```

### High latency or timeouts
- Check system RAM (needs 8GB+ for most models)
- Verify Ollama has GPU access if available
- Monitor: `ollama serve` output in separate terminal
- Try temperature=0.0 (faster, more deterministic)

### Statistics showing as "N/A"
- Ensure `benchmark_dataset.json` is in project root
- Verify CSV files in `results/` folder are not corrupted
- Re-run: `python run_full_experiment.py` to regenerate data

### Memory usage too high
- Use smaller models: Llama 3.2 (3B) over Gemma 2 (9B)
- Reduce context window in model configuration
- Monitor with: `python example_integrated_stats.py`

## 📚 Documentation

For detailed information, see:

- **[START_HERE.md](START_HERE.md)** - 2-minute project overview
- **[QUICK_START.md](QUICK_START.md)** - Detailed setup guide
- **[ASSISTANT_DASHBOARD_GUIDE.md](ASSISTANT_DASHBOARD_GUIDE.md)** - Complete feature manual (20 pages)
- **[UI_REFERENCE_GUIDE.md](UI_REFERENCE_GUIDE.md)** - Visual UI reference
- **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** - Navigation hub

## 🛠️ Development

### Project Stack
- **Framework**: Streamlit 1.32+
- **Data**: Pandas 2.0+, NumPy
- **Visualization**: Matplotlib 3.8+, Seaborn 0.13+
- **Validation**: Pydantic 2.6+
- **HTTP**: httpx 0.27+
- **Monitoring**: psutil 5.9+
- **Inference**: Ollama API (HTTP)

### Adding New Models
1. Ensure model is available in Ollama: `ollama pull model_name`
2. Update benchmark dataset if new comparison needed
3. Stats calculator automatically detects new models

### Extending the Dashboard
- Modify [ollama_bench/scripts/assistant_with_dashboard.py](ollama_bench/scripts/assistant_with_dashboard.py)
- Use [ollama_bench/benchmarking/accurate_stats.py](ollama_bench/benchmarking/accurate_stats.py) for statistics

### Running Tests
```bash
# Quick functionality test
python test_run.py

# Verify statistics accuracy
python example_integrated_stats.py
```

## 🚀 Deployment

### Docker (Optional)
```bash
docker build -t infer-edge .
docker run -p 8501:8501 -p 11434:11434 infer-edge
```

### Cloud Deployment
For Azure, AWS, or GCP deployment, see [DEPLOYMENT.md](DEPLOYMENT.md) (if available).

## 📊 Performance Benchmarks

### Relative Performance (vs Llama 3.2)
- **Gemma 3 (4B)**: 91% throughput, 1.2x latency
- **Gemma 2 (9B)**: 45% throughput, 2.8x latency, higher accuracy

### Edge Deployment Suitability
| Model | Speed | Quality | Memory | Recommendation |
|-------|-------|---------|--------|-----------------|
| **Llama 3.2** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | **🚀 BEST** |
| Gemma 3 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Good |
| Gemma 2 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | Quality-focused |

## 📞 Support & Contributing

- **Issues**: Report bugs on GitHub
- **Discussions**: Ask questions in GitHub Discussions
- **Pull Requests**: Contributions welcome!

## 📄 License

MIT License - See LICENSE file for details

## 👤 Author

**Satwik Shahi**
- GitHub: [@Satwikshahi4236](https://github.com/Satwikshahi4236)
- Email: satwikshahi4236@gmail.com
- Repository: [Infer_Edge](https://github.com/Satwikshahi4236/Infer_Edge)

---

## 🎓 Version Info

- **Project**: Infer Edge v1.0
- **Status**: Production Ready ✅
- **Last Updated**: 2024
- **Python**: 3.8+
- **Ollama**: Tested with latest version

**Made with ❤️ for efficient edge AI inference**
