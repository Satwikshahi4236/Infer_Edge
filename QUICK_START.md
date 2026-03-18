# 🤖 AI Assistant + Dashboard - Quick Start

## 30-Second Setup

### Prerequisites
- ✅ Ollama installed and running
- ✅ Python 3.8+
- ✅ Dependencies installed

### Step 1: Start Ollama
```powershell
ollama serve
```
(Keep this running in a separate terminal)

### Step 2: Run the Dashboard
```powershell
# Option A: Double-click the launcher
run_assistant_dashboard.bat

# Option B: PowerShell
.\run_assistant_dashboard.ps1

# Option C: Manual Streamlit
streamlit run ollama_bench\scripts\assistant_with_dashboard.py
```

### Step 3: Open Your Browser
- URL: `http://localhost:8501`
- Should open automatically

---

## What You'll See

### 💬 Tab 1: AI Assistant
1. **Select Model** - Choose `llama3.2:3b` (default)
2. **Adjust Temperature** - 0.0 = deterministic, 1.0 = creative
3. **Ask a Question** - Enter your query
4. **Get Response** - See generation metrics and structured output

Example queries:
- "What is machine learning?"
- "Solve: 2x + 5 = 13"
- "Explain quantum computing"

### 📊 Tab 2: Dashboard
1. **See Llama Highlights** - Red cards showing performance
2. **View Charts** - Throughput, latency, memory comparisons
3. **Check Rankings** - Best models for each metric
4. **Analyze Temperature** - How temperature affects performance

Key metrics:
- **Tokens/Sec**: Higher = faster (throughput)
- **Latency**: Lower = faster (response time)
- **Memory**: Lower = more efficient

---

## Llama Model Stats (from your data)

### 🦙 llama3.2:3b Performance

| Metric | Value |
|--------|-------|
| **Throughput** | 38.59 ± 14.43 tokens/sec |
| **Latency** | 4.61 ± 2.86 seconds |
| **Memory** | 127.4 ± 0.2 MB |
| **Ranking** | #1 (Best) in both throughput & latency |

### Compared to Other Models
- ✅ **88.6% faster** than gemma2:9b
- ✅ **36.8% faster** than gemma3:4b
- ✅ **Fastest response time** (4.61s vs 6.10s, 28.30s)

---

## Common Tasks

### Chat with Different Models
1. Click the model dropdown in Tab 1
2. Select a different model
3. Enter your query
4. View metrics below the response

### Compare Models Performance
1. Go to Tab 2: Dashboard
2. Use "Select Models to Compare" in sidebar
3. View charts and rankings
4. Check key insights section

### Analyze Temperature Impact
1. Go to Tab 2: Dashboard
2. Scroll to "Temperature Impact Analysis"
3. View line charts showing performance changes
4. Check detailed statistics table

### Get Model Rankings
1. In Tab 2, scroll down
2. See auto-calculated rankings:
   - Best throughput
   - Best latency (responsiveness)
   - Best memory usage (efficiency)

---

## Troubleshooting

### ❌ "Could not connect to Ollama"
```powershell
# Make sure Ollama is running
ollama serve
```

### ❌ "No benchmark data found"
```powershell
# Run the experiment first
python scripts/run_experiments.py
```

### ❌ Charts not showing
- Refresh browser (F5)
- Check browser console (F12)
- Ensure matplotlib/seaborn installed

### ❌ Model not responding
- Try a simpler question
- Check Ollama logs
- Verify model is installed: `ollama list`

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+L` | Clear Streamlit cache |
| `Ctrl+C` | Stop the app (in terminal) |
| `F5` | Refresh browser |
| `F12` | Open browser developer tools |

---

## Configuration Options

### Change Results Directory
In Tab 2 Dashboard, update "Results Directory":
```
./results   ← Default
C:/path/to/results   ← Custom path
```

### Change Ollama URL
Edit `assistant_with_dashboard.py` line with:
```python
manager = ModelManager(base_url="http://localhost:11434")
```

### Adjust Temperature Range
In Tab 1, change slider:
```
0.0  ← Very deterministic
0.5  ← Balanced
1.0  ← Very creative
```

---

## Next Steps

1. **Explore Models**: Try different queries with various models
2. **Compare Performance**: View the dashboard and analyze stats
3. **Read Full Guide**: See `ASSISTANT_DASHBOARD_GUIDE.md` for details
4. **Analyze Stats**: Run `python example_integrated_stats.py`
5. **Customize**: Modify prompts or add your own models

---

## File Reference

| File | Purpose |
|------|---------|
| `run_assistant_dashboard.bat` | Windows launcher (double-click) |
| `run_assistant_dashboard.ps1` | PowerShell launcher |
| `ollama_bench/scripts/assistant_with_dashboard.py` | Main Streamlit app |
| `ollama_bench/benchmarking/accurate_stats.py` | Statistics module |
| `example_integrated_stats.py` | Command-line example |
| `ASSISTANT_DASHBOARD_GUIDE.md` | Full documentation |
| `INTEGRATION_SUMMARY.md` | Technical details |
| `results/master_benchmark_results.csv` | Benchmark data |

---

## Performance Tips

### For Faster Responses
- Use llama3.2:3b (already fastest!)
- Set temperature to 0.0
- Ask simpler questions

### For Better Quality
- Use temperature 0.3-0.5
- Be more specific in prompts
- Ask step-by-step questions

### For Resource Efficiency
- Monitor memory in dashboard
- Close other apps
- Check system RAM usage

---

## Getting Help

1. **Dashboard Issues**: Check browser console (F12)
2. **Model Issues**: Check Ollama logs
3. **Data Issues**: Verify CSV file exists in `results/`
4. **Code Issues**: Review error messages in terminal
5. **Full Docs**: Read `ASSISTANT_DASHBOARD_GUIDE.md`

---

## Example Prompts to Try

```
# Logic Questions
"If all dogs are animals, and Fido is a dog, is Fido an animal?"

# Math Problems
"A train leaves at 2 PM at 60 mph. Another at 3 PM at 80 mph. When do they meet?"

# Reasoning
"If John > Mary > Susan > Lisa in height, who is second tallest?"

# Calculations
"A farmer has 12 apples. Gives 1/3 to friend, 1/4 to neighbor, eats 2. How many left?"

# Creative
"Write a haiku about programming"

# Technical
"Explain machine learning in simple terms"
```

---

## Performance Comparison Summary

Based on your benchmark data:

### 🥇 Best Overall: llama3.2:3b
- Fastest throughput (38.59 t/s)
- Fastest response (4.61s)
- Excellent for most use cases

### 🥈 Good Alternative: gemma3:4b
- Good throughput (28.22 t/s)
- Reasonable response time (6.10s)
- Similar memory usage

### 🥉 Large Model: gemma2:9b
- Slowest performance (4.40 t/s)
- Slowest response (28.30s)
- For very specific tasks

---

**Ready to go? Run: `run_assistant_dashboard.bat`**

**Questions? See: `ASSISTANT_DASHBOARD_GUIDE.md`**
