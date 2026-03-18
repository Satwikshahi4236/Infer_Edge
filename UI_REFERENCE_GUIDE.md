# 🎨 Visual UI Reference Guide

## Application Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  🤖 AI Assistant with Benchmark Dashboard                      │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ 💬 AI Assistant              │ 📊 Dashboard & Stats          │
│ (TAB 1)                      │ (TAB 2)                       │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────────────┐                                   │
│  │ Configuration       │  ┌──────────────────────────────┐ │
│  ├─────────────────────┤  │ 📋 Filters (Sidebar)         │ │
│  │ Select Model:       │  │ Select Models to Compare:    │ │
│  │                     │  │ ☑️  gemma2:9b              │ │
│  │  [llama3.2:3b ▼]  │  │ ☑️  gemma3:4b              │ │
│  │                     │  │ ☑️  llama3.2:3b            │ │
│  │ Temperature:        │  │                              │ │
│  │ [=====●============] 0.5│                              │ │
│  │                     │  └──────────────────────────────┘ │
│  └─────────────────────┘                                   │
│                                                              │
│  ┌──────────────────────────┐  ┌─────────────────────────┐ │
│  │ Ask a Question:          │  │ 🦙 Llama Highlights    │ │
│  │                          │  ├─────────────────────────┤ │
│  │ [════════════════════════]│  │ Model: llama3.2:3b     │ │
│  │ [════════════════════════]│  │ Avg Tokens/Sec: 38.59  │ │
│  │ [════════════════════════]│  │ Avg Latency: 4.61s     │ │
│  │                          │  │ Avg Memory: 127.4 MB   │ │
│  │ [🔍 Get Response]       │  └─────────────────────────┘ │
│  └──────────────────────────┘                              │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Response Content:                                      │  │
│  │ ┌────────────────────┬─────────────────────────────┐ │  │
│  │ │ Response           │ Generation Metrics          │ │  │
│  │ ├────────────────────┼─────────────────────────────┤ │  │
│  │ │ {                  │ Tokens/Sec: 38.59 t/s      │ │  │
│  │ │   status: "ok"     │ Total Latency: 4.61s       │ │  │
│  │ │   message: "..."   │ Prompts Tokens: 55         │ │  │
│  │ │   data: {...}      │ Completion Tokens: 169     │ │  │
│  │ │ }                  │                             │ │  │
│  │ └────────────────────┴─────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ ▼ Full Details                                         │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Dashboard Tab (Expanded)

```
┌────────────────────────────────────────────────────────────────┐
│     📊 Model Performance Dashboard                              │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  📋 Filters (Sidebar)                                         │
│  ├─ Select Models to Compare                                │
│  │  ☑️  gemma2:9b    ☑️  gemma3:4b    ☑️  llama3.2:3b   │
│  │                                                           │
│  └─ Legend                                                   │
│     🔴 Red = Llama models                                   │
│     🔵 Teal = Other models                                  │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│ 🦙 Llama Model Highlights                                      │
│ ─────────────────────────────────────────────────────────────  │
│ ┌────────────────────────────────────────────────────────┐   │
│ │ Model: llama3.2:3b                                     │   │
│ │ Avg Tokens/Sec: 38.59 t/s                             │   │
│ │ Avg Latency: 4.61s                                    │   │
│ │ Avg Memory: 127.4 MB                                  │   │
│ └────────────────────────────────────────────────────────┘   │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│ 📈 Comparative Analysis                                         │
│ ─────────────────────────────────────────────────────────────  │
│ Overall Model Comparison (Aggregated)                         │
│                                                                │
│ Table:                                                        │
│ ┌─────────────┬────────┬──────────┬──────────┬─────────────┐ │
│ │ model       │ tokens │ latency  │ memory   │ quality     │ │
│ ├─────────────┼────────┼──────────┼──────────┼─────────────┤ │
│ │llama3.2:3b │ 38.59  │ 4.61s    │ 127.4 MB │ N/A         │ │
│ │gemma3:4b   │ 28.22  │ 6.10s    │ 127.5 MB │ N/A         │ │
│ │gemma2:9b   │ 4.40   │ 28.30s   │ 127.3 MB │ N/A         │ │
│ └─────────────┴────────┴──────────┴──────────┴─────────────┘ │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│ 📊 Performance Charts                                           │
│ ─────────────────────────────────────────────────────────────  │
│                                                                │
│  ┌─────────────────────┐  ┌─────────────────────────────┐   │
│  │ Tokens / Sec        │  │ Total Latency               │   │
│  │                     │  │                             │   │
│  │ 50 ┐               │  │ 30 ┐                         │   │
│  │    │    ┌────┐     │  │    │                    ┌───┐│   │
│  │ 40 │    │LL  │     │  │ 25 │                    │ G ││   │
│  │    │    │    │     │  │    │    ┌───┐           │ 2 ││   │
│  │ 30 │    │    │  ┌──│  │ 20 │    │ G │  ┌────┐  │   ││   │
│  │    │ ┌──└────┘  │  │  │    │ ┌──└───┘  │ LL  │  │   ││   │
│  │ 20 │ │          │  │  │ 15 │ │         │ 3   │  │   ││   │
│  │    │ │      ┌───┘  │  │    │ │      ┌──└─────┘  │   ││   │
│  │ 10 │ │      │ G3   │  │ 10 │ │      │ G3        │   ││   │
│  │    │ │  ┌───┘      │  │    │ │  ┌───┘           │   ││   │
│  │  0 └─┴──┴──────────┘  │  5 └─┴──┴───────────────┘   ││   │
│  │                       │  │                             │   │
│  │    LL=Llama  G3=Gemma3│  │    G2=Gemma2               │   │
│  │    G2=Gemma2          │  │    LL=Llama  G3=Gemma3     │   │
│  └─────────────────────┘  └─────────────────────────────┘   │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ Memory Usage by Model                                   │ │
│  │                                                         │ │
│  │          ┌─────┐     ┌──────┐     ┌──────┐           │ │
│  │ 150 ┐    │     │     │      │     │      │           │ │
│  │     │    │ LL  │     │ G3   │     │ G2   │           │ │
│  │ 128 │    │ 3   │ (2) │ 4b   │ (1) │ 9b   │           │ │
│  │     │    │(2)  │     │      │     │      │           │ │
│  │ 100 └────┴─────┴─────┴──────┴─────┴──────┴───────────┘ │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│ 🌡️  Temperature Impact Analysis                                │
│ ─────────────────────────────────────────────────────────────  │
│                                                                │
│  Performance at Different Temperatures                       │
│  Model          │ Temp 0.0        │ Temp 0.7                │
│  ───────────────┼─────────────────┼──────────────────────── │
│  llama3.2:3b    │ 39.36 t/s       │ 37.83 t/s              │
│  gemma3:4b      │ 28.24 t/s       │ 28.20 t/s              │
│  gemma2:9b      │ 4.13 t/s        │ 4.67 t/s               │
│                                                                │
│  Throughput vs Temperature    │  Response Time vs Temp      │
│  ───────────────────────────  │  ────────────────────────  │
│  50 ┐  LL (solid)            │ 35 ┐  G2 (solid)           │
│     │  /‾‾ G3 (solid)        │    │  /‾‾ LL (solid)        │
│  40 │ /                      │ 30 │ /                      │
│     │/                       │    │/                       │
│  30 │                        │ 25 │                        │
│     │      G2 (solid)        │    │  G3 (solid)            │
│  20 │      ___               │ 20 │  ___                   │
│     │       ‾‾              │    │   ‾‾                   │
│  10 │                        │ 15 │                        │
│     │                        │    │                        │
│   0 └────────────────────────┘ 10 └────────────────────────┘
│     0.0       0.35      0.7      │  0.0       0.35      0.7
│   Temperature                    │   Temperature             │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│ 💡 Key Insights                                                 │
│ ─────────────────────────────────────────────────────────────  │
│ ℹ️  llama3.2:3b is 45% faster than average                    │
│ ✨ Throughput advantage: +43.9%                               │
│ 💾 Memory efficient: 127.4 MB                                 │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## Color Scheme

### Model Highlighting
```
🔴 RED (#FF6B6B)   = Llama Models
   > llama3.2:3b
   > llama2:7b
   > etc.

🔵 TEAL (#4ECDC4)  = Other Models
   > gemma2:9b
   > gemma3:4b
   > mistral:7b
   > etc.
```

### Status Colors
```
🟢 GREEN  = Success / Positive
🟡 YELLOW = Warning / Caution
🔵 CYAN   = Information / Neutral
🔴 RED    = Error / Highlight
```

---

## Screen Sizes

### Desktop (1200+px)
- Full two-column layout
- All charts side-by-side
- Sidebar visible
- Optimal experience

### Tablet (768-1200px)
- Single column with tabs
- Charts stack vertically
- Sidebar collapses
- Good experience

### Mobile (0-768px)
- Full width content
- Charts scale down
- All controls accessible
- Readable text

---

## Key Statistics Card

```
┌──────────────────────────────────────┐
│ 🤖 Model Name                        │
│ ─────────────────────────────────────│
│ Avg Tokens/Sec: XX.XX t/s           │
│ Avg Latency: X.XXs                  │
│ Avg Memory: XXX.X MB                │
│ Quality Score: XX.X%                │
│ ─────────────────────────────────────│
│ Additional Info:                     │
│ • Rank: #1 (Best)                   │
│ • Runs: 10                          │
│ • Range: Min - Max                  │
└──────────────────────────────────────┘
```

---

## Chart Types Used

### Bar Charts
- Throughput comparison
- Latency comparison
- Memory usage comparison
- Value labels on bars

### Line Charts
- Temperature impact on throughput
- Temperature impact on latency
- Multiple model comparisons
- Grid for readability

### Data Tables
- Detailed statistics
- Model comparisons
- Temperature analysis
- Sortable columns

---

## Interactive Elements

### Dropdowns
```
Model Selection [llama3.2:3b ▼]
Results Directory [./results    ]
```

### Sliders
```
Temperature [━━━●━━━━━━] 0.5
            0.0      1.0
```

### Checkboxes (Sidebar)
```
☑️  gemma2:9b
☑️  gemma3:4b
☑️  llama3.2:3b
□   other model
```

### Buttons
```
[🔍 Get Response]  - Primary action
[📋 Full Details] - Expandable section
```

---

## Text Input Areas

### Query Input
```
Ask a Question:
┌────────────────────────────────────────┐
│ What is machine learning?              │
│                                        │
│                                        │
└────────────────────────────────────────┘
```

### Results Directory
```
Results Directory
┌────────────────────────────┐
│ ./results                  │
└────────────────────────────┘
```

---

## Information Display

### Response Output
```
Response
┌─────────────────────────────┐
│ {                           │
│   "status": "ok",          │
│   "message": "...",        │
│   "data": {               │
│     ...                   │
│   }                       │
│ }                         │
└─────────────────────────────┘
```

### Metric Cards
```
Tokens/Sec
38.59 t/s

Total Latency
4.61s

Completion Tokens
169
```

---

## Navigation

### Tab Selection
```
┌──────────────────────────────────────┐
│ 💬 AI Assistant | 📊 Dashboard & Stats │
└──────────────────────────────────────┘
```

### Sidebar
```
Left Side
├─ Configuration
│  └─ Results Directory
├─ Filters
│  └─ Select Models
└─ About
   └─ Legend & Info
```

---

## Legend

```
┌─────────────────────────┐
│ ℹ️ About                 │
├─────────────────────────┤
│ AI Assistant Dashboard  │
│ Combined chat and       │
│ benchmark analysis      │
│                         │
│ Legend:                 │
│ 🔴 Red = Llama models  │
│ 🔵 Teal = Other models │
│                         │
│ Powered by Streamlit    │
└─────────────────────────┘
```

---

## Expected Output Examples

### Chat Response Example
```
Question: "Solve: 2x + 5 = 13"

Response
{
  "status": "ok",
  "message": "Equation solution",
  "data": {
    "equation": "2x + 5 = 13",
    "steps": ["2x = 8", "x = 4"],
    "answer": "x = 4"
  }
}

Metrics
Tokens/Sec: 38.59 t/s
Total Latency: 4.61s
Completion Tokens: 55
```

### Dashboard Statistics
```
Overall Model Comparison

Model         Throughput    Latency    Memory
────────────────────────────────────────────
llama3.2:3b   38.59 t/s     4.61s      127.4 MB
gemma3:4b     28.22 t/s     6.10s      127.5 MB
gemma2:9b      4.40 t/s    28.30s      127.3 MB
```

---

This visual guide shows you exactly what to expect when running the application!

**Ready to see it?** Run: `run_assistant_dashboard.bat`
