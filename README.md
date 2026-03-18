# Ollama Local AI Assistant — Production Benchmark System

A comprehensive benchmarking and evaluation framework for evaluating small language models (3B-7B) running locally via Ollama with deterministic JSON output, structured validation, and detailed performance analysis.

## System Overview

```
ollama-benchmark/
├── src/
│   ├── __init__.py
│   ├── config.py                 # Configuration management
│   ├── models/                   # Model management layer
│   │   ├── __init__.py
│   │   ├── base.py              # Abstract model interface
│   │   ├── ollama_client.py      # Ollama API wrapper
│   │   └── model_manager.py      # Model lifecycle management
│   ├── schemas/                  # JSON schema & Pydantic models
│   │   ├── __init__.py
│   │   ├── output_schemas.py    # Pydantic models for structured outputs
│   │   └── validation.py         # JSON schema validation
│   ├── inference/                # Core inference pipeline
│   │   ├── __init__.py
│   │   ├── prompt_builder.py    # Prompt construction & templates
│   │   ├── executor.py          # Inference execution
│   │   └── retry_handler.py     # Retry logic & fallbacks
│   ├── benchmarking/             # Performance measurement
│   │   ├── __init__.py
│   │   ├── metrics.py           # Metric collection
│   │   ├── profiler.py          # Resource profiling
│   │   └── timer.py             # Precise timing utilities
│   ├── experiments/              # Experiment orchestration
│   │   ├── __init__.py
│   │   ├── experiment.py        # Experiment base class
│   │   ├── runner.py            # Experiment runner
│   │   └── protocols.py         # Benchmark protocols
│   ├── logging_/                 # Structured logging
│   │   ├── __init__.py
│   │   ├── experiment_logger.py # Experiment tracking
│   │   ├── serialization.py     # Output serialization
│   │   └── reporters.py         # Result reporting
│   ├── analysis/                 # Post-run analysis
│   │   ├── __init__.py
│   │   ├── aggregator.py        # Result aggregation
│   │   ├── statistics.py        # Statistical analysis
│   │   └── visualizer.py        # Plotting & charts
│   └── utils/                    # Utilities
│       ├── __init__.py
│       ├── environment.py       # Environment setup
│       ├── hardware.py          # Hardware detection
│       └── decorators.py        # Timing & profiling decorators
├── experiments/
│   ├── benchmark_suite.py        # Main benchmark runner
│   ├── temperature_experiment.py # Temp 0 vs 0.7 analysis
│   ├── memory_profile.py         # Memory usage profiling
│   └── output_quality.py         # Output quality evaluation
├── notebooks/
│   ├── analysis.ipynb           # Jupyter analysis notebook
│   └── visualization.ipynb      # Result visualization
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_schemas.py
│   ├── test_inference.py
│   └── test_benchmarking.py
├── data/
│   ├── prompts/                 # Input prompts
│   │   ├── classification.txt
│   │   ├── summarization.txt
│   │   └── reasoning.txt
│   ├── outputs/                 # Experiment outputs
│   │   ├── metrics/
│   │   ├── logs/
│   │   └── results/
│   └── schemas/                 # JSON schemas
│       ├── classification_schema.json
│       ├── summarization_schema.json
│       └── reasoning_schema.json
├── config/
│   ├── default.yaml             # Default configuration
│   ├── models.yaml              # Model specifications
│   └── experiments.yaml         # Experiment definitions
├── requirements.txt
├── setup.py
└── docker/
    ├── Dockerfile              # Container for reproducibility
    └── docker-compose.yml      # Ollama + app stack
```

## Key Features

### 1. **Model Management**
- Automatic model download & caching
- Memory-efficient model switching
- GPU/CPU allocation per model
- Model version tracking

### 2. **Deterministic Output**
- JSON schema enforcement with Pydantic
- Validation before processing
- Automatic retry with exponential backoff
- Fallback strategies for failed outputs

### 3. **Comprehensive Benchmarking**
- Tokens per second (tokens/sec)
- Time to first token (TTFT)
- Total latency
- Memory usage (peak, average)
- GPU utilization
- Temperature stability

### 4. **Temperature Analysis**
- Temperature 0 (deterministic): Best for classification, reasoning
- Temperature 0.7 (stochastic): Measure output diversity
- Entropy calculation
- Variance analysis

### 5. **Experiment Tracking**
- Structured logging with metadata
- Experiment replication via seeds
- Results aggregation
- Statistical significance testing

### 6. **Analysis Pipeline**
- Comparative performance metrics
- Output quality evaluation
- Resource efficiency analysis
- Cost-per-inference calculation

## Getting Started

### Prerequisites
- Python 3.10+
- Ollama installed locally (`https://ollama.ai`)
- 16GB+ RAM (for 7B models)
- Optional: GPU with CUDA support

### Installation

```bash
# Clone repository
git clone <repo-url>
cd ollama-benchmark

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Pull models into Ollama
ollama pull llama2:3b
ollama pull phi:mini
ollama pull mistral:7b

# Start Ollama in background
ollama serve &
```

### Quick Start

```python
from src.experiments.benchmark_suite import run_full_benchmark

# Run complete benchmark suite
results = run_full_benchmark(
    models=['llama3.2:3b', 'phi:mini', 'mistral:7b'],
    task='classification',
    num_runs=5,
    temperatures=[0, 0.7]
)

# Results saved to data/outputs/
print(results.summary_stats())
```

## Architecture Decisions

### Layer 1: Models
- **Ollama API**: Provides unified interface to all models
- **Direct HTTP**: Low latency, simple integration
- No model code in application layer

### Layer 2: Inference
- **Executor pattern**: Separates prompt building from execution
- **Retry handler**: Graceful failure recovery
- **Validation first**: Check output schema before metrics collection

### Layer 3: Metrics
- **Streaming tokens**: Accurate token counting
- **Precise timing**: Separate TTFT from completion latency
- **Resource profiling**: Process-level memory tracking

### Layer 4: Experiments
- **Protocol-based**: Run same test across all models
- **Reproducibility**: Seed + hyperparameter logging
- **Aggregation**: Multi-run averaging for stability

### Layer 5: Logging
- **Structured output**: JSON for machine parsing
- **Hierarchical**: Experiment > run > inference
- **Async writes**: Non-blocking I/O

## Configuration

### models.yaml
```yaml
models:
  llama3.2:3b:
    endpoint: http://localhost:11434
    timeout: 300
    context_window: 8192
    max_tokens: 2048
  
  phi:mini:
    endpoint: http://localhost:11434
    timeout: 300
    context_window: 2048
    max_tokens: 1024
  
  mistral:7b:
    endpoint: http://localhost:11434
    timeout: 300
    context_window: 32768
    max_tokens: 4096

benchmarking:
  warmup_runs: 2
  measurement_runs: 5
  temperatures: [0.0, 0.7]
  batch_sizes: [1]
  timeout_sec: 300

logging:
  level: INFO
  output_dir: data/outputs
  format: json
```

## Output Structure

Results are saved hierarchically:

```
data/outputs/
└── 20240315_144532/  # Timestamp
    ├── metadata.json
    │   ├── models
    │   ├── hardware
    │   ├── start_time
    │   └── git_hash
    ├── llama3.2:3b/
    │   ├── classification_temp0.json
    │   ├── classification_temp0.7.json
    │   ├── metrics_summary.csv
    │   └── memory_profile.json
    ├── phi:mini/
    │   ├── classification_temp0.json
    │   ├── classification_temp0.7.json
    │   ├── metrics_summary.csv
    │   └── memory_profile.json
    ├── mistral:7b/
    │   ├── classification_temp0.json
    │   ├── classification_temp0.7.json
    │   ├── metrics_summary.csv
    │   └── memory_profile.json
    ├── comparative_analysis.json
    │   ├── fastest_model
    │   ├── most_accurate
    │   ├── best_quality_per_token
    │   └── memory_efficient
    └── summary_report.html
```

## Running Experiments

### Full Benchmark Suite
```bash
python -m src.experiments.benchmark_suite --models all --tasks all --runs 5
```

### Temperature Analysis Only
```bash
python -m src.experiments.temperature_experiment --model llama3.2:3b --runs 10
```

### Memory Profiling
```bash
python -m src.experiments.memory_profile --models all --sample_interval 0.1
```

### Custom Experiment
```python
from src.experiments.runner import ExperimentRunner
from src.experiments.protocols import ClassificationProtocol

runner = ExperimentRunner()
protocol = ClassificationProtocol(
    model='mistral:7b',
    temperature=0.0,
    num_runs=5
)
results = runner.execute(protocol)
```

## Evaluation Methodology

### Performance Metrics
1. **Throughput**: Tokens per second
2. **Latency**: TTFT + completion time
3. **Efficiency**: Tokens/sec/GB memory
4. **Stability**: Coefficient of variation

### Quality Metrics
1. **Schema compliance**: % valid outputs
2. **Semantic consistency**: Cosine similarity across runs
3. **Factual accuracy**: Ground truth comparison
4. **Output diversity**: Entropy at temperature 0.7

### Resource Metrics
1. **Peak memory**: Maximum RAM during inference
2. **GPU memory**: VRAM usage
3. **CPU utilization**: System load average
4. **Cache efficiency**: Model cache hits

## Advanced Usage

### Custom JSON Schemas
```python
from src.schemas.output_schemas import BaseOutput, Field

class CustomAnalysis(BaseOutput):
    topic: str = Field(..., description="Main topic")
    entities: list[str] = Field(default_factory=list, description="Named entities")
    sentiment: float = Field(..., ge=-1, le=1, description="Sentiment score")
    confidence: float = Field(..., ge=0, le=1, description="Result confidence")
```

### Retry with Custom Strategy
```python
from src.inference.retry_handler import RetryConfig, ExponentialBackoff

config = RetryConfig(
    max_retries=3,
    backoff=ExponentialBackoff(base=1.0, max=30.0),
    validate_schema=True,
    fallback_value={"status": "failed", "reason": "max_retries_exceeded"}
)
```

### Real-time Monitoring
```python
from src.benchmarking.profiler import SystemProfiler

profiler = SystemProfiler(sample_interval=0.1)
with profiler.track():
    result = model.generate(prompt)
    
print(f"Peak memory: {profiler.peak_memory_mb:.2f} MB")
print(f"Avg CPU: {profiler.avg_cpu_percent:.1f}%")
```

## Troubleshooting

### Ollama Connection Issues
```bash
# Verify Ollama is running
curl http://localhost:11434/api/generate

# Check model availability
ollama list

# Pull model manually
ollama pull mistral:7b
```

### Memory Issues
```python
# Enable model offloading
config.models.llama3_2_3b.gpu_layers = 10  # Reduce from 40

# Or use CPU-only mode
config.models.llama3_2_3b.use_cpu = True
```

### Slow Inference
- Check GPU availability: `nvidia-smi`
- Monitor: `ollama serve` logs
- Profile: Use `memory_profile.py` to identify bottlenecks

## Contributing

1. Add new benchmark protocols in `src/experiments/protocols.py`
2. Create custom validation schemas in `src/schemas/`
3. Extend analysis in `src/analysis/`
4. Update tests in `tests/`

## References

- Ollama Documentation: https://github.com/ollama/ollama
- Pydantic: https://docs.pydantic.dev
- JSON Schema: https://json-schema.org
- Benchmarking Best Practices: https://www.acm.org/binaries/content/assets/publications/tompkins_10.pdf

## License

MIT
