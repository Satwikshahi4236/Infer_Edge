# Ollama Benchmark System — Implementation Guide

## Architecture Overview

This system is built on **layered separation of concerns** for maximum modularity and testability:

### Layer 1: Model Interface (models/)
- **Responsibility**: Unified access to all models via Ollama API
- **Components**:
  - `OllamaClient`: Low-level HTTP API wrapper
  - `ModelManager`: High-level model lifecycle (loading, inference, metrics)
  - `InferenceResult`: Dataclass with timing & token metrics

### Layer 2: Schema & Validation (schemas/)
- **Responsibility**: Enforce deterministic, valid output structure
- **Components**:
  - `OutputValidator`: Pydantic-based validation + JSON schema
  - Task-specific schemas (ClassificationOutput, SentimentOutput, etc.)
  - `create_schema_prompt()`: Auto-generates constraint prompts

### Layer 3: Inference Pipeline (inference/)
- **Responsibility**: Execute inference with robustness
- **Components**:
  - `RetryHandler`: Exponential backoff + adaptive retry
  - Error types: InferenceError, ValidationError, SchemaValidationError
  - Fallback strategies for failure scenarios

### Layer 4: Metrics & Profiling (benchmarking/)
- **Responsibility**: Collect performance data
- **Components**:
  - `InferenceMetrics`: Single-run metrics dataclass
  - `AggregatedMetrics`: Multi-run statistics
  - `MetricsCollector`: In-memory aggregation
  - `SystemProfiler`: Real-time resource monitoring

### Layer 5: Experiment Orchestration (experiments/)
- **Responsibility**: Coordinate benchmark runs
- **Components**:
  - `BenchmarkSuite`: Main runner
  - Protocol classes: Encapsulate benchmark workflows
  - Result aggregation & comparative analysis

### Layer 6: Logging & Output (logging_/)
- **Responsibility**: Structured result persistence
- **Components**:
  - `ExperimentLogger`: Hierarchical result logging
  - `ResultSerializer`: Multi-format export (JSON, CSV, YAML)
  - Metadata tracking & report generation

---

## Installation & Setup

### Quick Start (Local)

```bash
# 1. Clone and setup environment
git clone <repo>
cd ollama-benchmark
python -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start Ollama server (in separate terminal)
ollama serve

# 4. Pull models
ollama pull llama2:3b
ollama pull phi:mini
ollama pull mistral:7b

# 5. Run benchmark
python -m src.experiments.benchmark_suite
```

### Docker Setup

```bash
# Build and run with docker-compose
docker-compose -f docker/docker-compose.yml up

# Access results in data/outputs/
```

### Verify Installation

```python
from src.config import get_config
from src.models.ollama_client import OllamaClient

# Check Ollama connection
client = OllamaClient()
models = client.list_models()
print(f"Available models: {models}")

# Test configuration
config = get_config()
print(f"Models configured: {list(config.config.models.keys())}")
```

---

## Core Usage Examples

### Example 1: Basic Inference with Metrics

```python
from src.models.ollama_client import ModelManager
from src.config import ModelConfig
from src.benchmarking.metrics import SystemProfiler

# Setup model
config = ModelConfig(name='mistral:7b')
model = ModelManager(config)

# Run inference with profiling
profiler = SystemProfiler(sample_interval=0.1)
profiler.start()

result = model.generate(
    prompt="Explain quantum computing in one sentence.",
    temperature=0.0
)

memory_metrics = profiler.stop()

print(f"Tokens/sec: {result.tokens_per_sec:.2f}")
print(f"TTFT: {result.time_to_first_token_sec:.3f}s")
print(f"Peak memory: {memory_metrics.peak_memory_mb:.1f}MB")
```

### Example 2: Validated JSON Output

```python
from src.schemas.output_schemas import (
    OutputValidator,
    create_schema_prompt,
    ClassificationOutput
)
from src.inference.retry_handler import (
    RetryHandler,
    DEFAULT_STRICT_RETRY
)

# Create prompt with schema constraint
prompt = create_schema_prompt(
    task='classification',
    instruction='Classify the sentiment',
    input_text='I love this product!'
)

# Execute with validation & retry
def generate():
    result = model.generate(prompt)
    return result.text

handler = RetryHandler(DEFAULT_STRICT_RETRY)
output = handler.execute_with_retry(
    generate,
    task='classification'
)

# Parse result
is_valid, parsed, error = OutputValidator.validate(
    'classification',
    output
)

if is_valid:
    print(f"Sentiment: {parsed.category}")
    print(f"Confidence: {parsed.confidence}")
```

### Example 3: Temperature Analysis

```python
from src.benchmarking.metrics import MetricsCollector
from src.experiments.benchmark_suite import BenchmarkSuite

suite = BenchmarkSuite()

# Run same prompt at different temperatures
prompt = "Write a creative story about a robot."

for temp in [0.0, 0.7]:
    for run in range(5):
        result = suite.models['mistral:7b'].generate(
            prompt=prompt,
            temperature=temp
        )
        print(f"Temp {temp}, Run {run+1}: {result.tokens_per_sec:.2f} tok/s")

# Analyze variance
cold_metrics = suite.metrics_collector.aggregate('mistral:7b', 'generation', 0.0)
hot_metrics = suite.metrics_collector.aggregate('mistral:7b', 'generation', 0.7)

print(f"\nTemperature 0.0: {cold_metrics.mean_tokens_per_sec:.2f} ± {cold_metrics.std_tokens_per_sec:.2f}")
print(f"Temperature 0.7: {hot_metrics.mean_tokens_per_sec:.2f} ± {hot_metrics.std_tokens_per_sec:.2f}")
```

### Example 4: Full Benchmark with Logging

```python
from src.experiments.benchmark_suite import run_full_benchmark

# Run complete benchmark
suite = run_full_benchmark(
    models=['llama3.2:3b', 'mistral:7b'],
    tasks=['classification', 'summarization', 'reasoning'],
    num_runs=5,
    temperatures=[0.0, 0.7]
)

# Retrieve results
summary = suite.get_summary_stats()

print("\n=== Benchmark Results ===")
for model_name, stats in summary['models'].items():
    print(f"\n{model_name}:")
    print(f"  Throughput: {stats['mean_tokens_per_sec']:.2f} tok/s")
    print(f"  Latency: {stats['mean_latency_ms']:.1f}ms")

# Results automatically saved to data/outputs/TIMESTAMP/
print(f"\nResults saved to: {suite.logger.experiment_path}")
```

### Example 5: Custom Retry Strategy

```python
from src.inference.retry_handler import (
    RetryConfig,
    ExponentialBackoff,
    BackoffStrategy
)

# Strict validation - fail on any schema error
strict_config = RetryConfig(
    max_retries=3,
    base_delay=1.0,
    max_delay=30.0,
    backoff_strategy=BackoffStrategy.EXPONENTIAL,
    validate_schema=True,
    validate_json=True,
    fallback_value=None  # Raise exception
)

# Lenient - try to extract something useful
lenient_config = RetryConfig(
    max_retries=2,
    base_delay=0.5,
    max_delay=10.0,
    backoff_strategy=BackoffStrategy.LINEAR,
    validate_schema=False,
    validate_json=True,
    fallback_value={
        'status': 'degraded',
        'message': 'Could not parse response'
    }
)

# Fast timeout - fail quickly for timeouts
fast_config = RetryConfig(
    max_retries=1,
    base_delay=0.1,
    max_delay=5.0,
    backoff_strategy=BackoffStrategy.CONSTANT,
    validate_schema=False,
    validate_json=False,
    fallback_value={'status': 'timeout'}
)
```

---

## Advanced Configuration

### Custom Output Schema

```python
from pydantic import BaseModel, Field, validator
from src.schemas.output_schemas import OutputValidator

class CustomAnalysisOutput(BaseModel):
    """Custom schema for specialized task."""
    input_text: str = Field(..., description="Original text")
    key_concepts: list[str] = Field(..., min_items=1, max_items=10)
    relationships: dict[str, list[str]] = Field(default_factory=dict)
    confidence_scores: dict[str, float] = Field(default_factory=dict)
    reasoning: str = Field(..., description="Reasoning chain")
    
    @validator('confidence_scores')
    def validate_scores(cls, v):
        for key, score in v.items():
            if not (0 <= score <= 1):
                raise ValueError(f"Score for '{key}' must be 0-1")
        return v

# Register schema
OutputValidator.SCHEMA_MAP['custom_analysis'] = CustomAnalysisOutput

# Use in benchmark
prompt = """Analyze this text and respond with JSON matching this schema:
{CustomAnalysisOutput schema}

Text: "Machine learning is transforming AI applications..."
"""
```

### Custom Experiment Protocol

```python
from dataclasses import dataclass
from typing import List
from src.experiments.benchmark_suite import BenchmarkSuite

@dataclass
class CustomProtocol:
    """Custom benchmark protocol."""
    model_name: str
    task: str
    temperature: float
    num_runs: int
    special_params: dict

def run_custom_protocol(suite: BenchmarkSuite, protocol: CustomProtocol):
    """Run custom benchmark protocol."""
    results = []
    
    for run in range(protocol.num_runs):
        # Custom logic here
        result = suite._run_single_benchmark(
            model_name=protocol.model_name,
            task=protocol.task,
            temperature=protocol.temperature,
            prompt=f"Custom prompt for {protocol.task}",
            run_id=run
        )
        results.append(result)
    
    return results

# Use
suite = BenchmarkSuite()
protocol = CustomProtocol(
    model_name='mistral:7b',
    task='reasoning',
    temperature=0.0,
    num_runs=3,
    special_params={'chain_of_thought': True}
)
results = run_custom_protocol(suite, protocol)
```

---

## Evaluation Methodology

### Metrics Explained

**1. Throughput (tokens/sec)**
- Higher is better
- Calculated as: total_tokens / completion_time_sec
- Influenced by: model size, prompt length, temperature

**2. Time to First Token (TTFT)**
- Latency until first token appears
- Critical for user-facing applications
- Generally faster with deterministic inference (temp=0)

**3. Total Latency**
- End-to-end inference time
- Includes prompt encoding + token generation
- Important for batch processing

**4. Memory Efficiency**
- Peak RAM usage during inference
- Average memory during inference
- Key for resource-constrained environments

**5. Output Quality**
- Schema validation success rate
- Semantic consistency across runs
- Factual accuracy vs ground truth

**6. Temperature Stability**
- Coefficient of variation at temp=0.0 vs 0.7
- Measure of determinism at temperature=0
- Variance in output entropy at temperature=0.7

### Statistical Analysis

```python
import numpy as np
from src.benchmarking.metrics import MetricsCollector

collector = MetricsCollector()

# After collecting metrics...
agg = collector.aggregate('mistral:7b', 'classification', 0.0)

# Key statistics
print(f"Mean: {agg.mean_tokens_per_sec:.2f}")
print(f"Std Dev: {agg.std_tokens_per_sec:.2f}")
print(f"Coefficient of Variation: {agg.std_tokens_per_sec / agg.mean_tokens_per_sec:.2%}")
print(f"Range: [{agg.min_tokens_per_sec:.2f}, {agg.max_tokens_per_sec:.2f}]")

# Efficiency metric
efficiency = agg.mean_tokens_per_sec / peak_memory_mb
print(f"Tokens/sec per MB: {efficiency:.3f}")
```

---

## Output Interpretation

### Result Directory Structure

```
data/outputs/
└── 20240315_144532/
    ├── metadata.json              # Experiment config & hardware info
    ├── experiment.log             # Full execution logs
    ├── summary_report.html        # Human-readable report
    │
    ├── llama3.2:3b/
    │   ├── metrics/
    │   │   ├── classification_temp0.0_143022.json
    │   │   ├── classification_temp0.7_143055.json
    │   │   └── ...
    │   └── llama3.2:3b_metrics.csv
    │
    ├── phi:mini/
    │   └── [same structure]
    │
    ├── mistral:7b/
    │   └── [same structure]
    │
    └── aggregated/
        ├── llama3.2:3b_classification_temp0.0.json
        ├── llama3.2:3b_classification_temp0.7.json
        └── ...
```

### Metrics JSON Format

```json
{
  "model_name": "mistral:7b",
  "task": "classification",
  "temperature": 0.0,
  "prompt_length": 45,
  "completion_length": 128,
  "timestamp": 1710520832,
  "success": true,
  "throughput": {
    "tokens_per_sec": 45.32,
    "total_latency_sec": 2.823,
    "time_to_first_token_sec": 0.087,
    "avg_token_latency_ms": 22.06
  },
  "memory": {
    "peak_memory_mb": 8452.3,
    "avg_memory_mb": 8201.5,
    "peak_memory_percent": 85.2,
    "samples": 28
  },
  "validation_passed": true,
  "output_valid": true,
  "retry_count": 0
}
```

---

## Troubleshooting

### Issue: Models not loading
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Manually pull model
ollama pull mistral:7b

# Check available disk space (models are ~3-15GB each)
df -h
```

### Issue: Slow inference
```python
# Check GPU availability
import torch
print(f"GPU available: {torch.cuda.is_available()}")

# Check Ollama GPU configuration
ollama show mistral:7b  # Check loaded layers

# Monitor system during inference
watch -n 0.5 nvidia-smi  # For GPU
top -p $(pgrep ollama)   # For CPU
```

### Issue: Memory errors
```python
# Reduce context window in config
config.models['mistral:7b'].context_window = 4096
config.models['mistral:7b'].max_tokens = 1024

# Run on CPU instead of GPU
config.models['mistral:7b'].use_cpu = True

# Reduce batch size (already 1, can't go lower)
```

### Issue: Timeout errors
```python
# Increase timeout
config.benchmark.timeout_sec = 600
config.models['mistral:7b'].timeout = 600

# Check network connectivity
curl -v http://localhost:11434/api/generate
```

---

## Performance Optimization Tips

1. **Use Temperature 0 for Classification**
   - Deterministic results
   - Faster inference
   - Better for validation

2. **Batch Small Prompts**
   - Amortize loading overhead
   - Better throughput
   - Profile memory trade-offs

3. **Pre-load Models**
   - Keep frequently-used models in memory
   - Configure `OLLAMA_KEEP_ALIVE`

4. **Monitor Resource Usage**
   - Use `SystemProfiler` during benchmarking
   - Identify memory bottlenecks
   - Plan for scaling

5. **Warm Up Before Measuring**
   - First few runs slower (cache warmup)
   - Use `warmup_runs` config parameter

---

## Next Steps

1. **Run Full Benchmark**: `python -m src.experiments.benchmark_suite`
2. **Analyze Results**: Open `data/outputs/TIMESTAMP/summary_report.html`
3. **Create Custom Evaluation**: Extend `OutputValidator` with domain-specific metrics
4. **Integrate into Pipeline**: Use `BenchmarkSuite` as library in production workflows
5. **Monitor Over Time**: Collect benchmark history for regression detection

---

## References & Resources

- **Ollama**: https://github.com/ollama/ollama
- **Pydantic**: https://docs.pydantic.dev
- **LLM Benchmarking**: https://huggingface.co/spaces/HuggingFaceH4/open_llm_leaderboard
- **Inference Optimization**: https://huggingface.co/docs/transformers/perf_infer_gpu_one
