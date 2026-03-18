# Implementation Summary

This document summarizes the implementations of the requested features for the Ollama benchmarking project.

## 1. Load Prompts from prompts.json

**File**: [benchmarking/prompt_loader.py](ollama_bench/benchmarking/prompt_loader.py)

The `load_prompts()` function now supports both text and JSON files:

```python
from benchmarking.prompt_loader import load_prompts

# Load from JSON file (returns list of strings)
prompts = load_prompts("prompts.json")

# Load from text file (one prompt per line)
prompts = load_prompts("prompts.txt")

# Iterate lazily
for prompt in iter_prompts("prompts.json"):
    print(prompt)
```

**JSON Format**: A simple array of strings
```json
[
  "What is the capital of France?",
  "Explain machine learning in simple terms.",
  "Write a short poem about nature."
]
```

A sample `prompts.json` file has been created in the project root.

---

## 2. Measure Memory Usage with psutil

**File**: [benchmarking/metrics.py](ollama_bench/benchmarking/metrics.py)

The `capture_memory_snapshot()` function captures memory usage of the current process:

```python
from benchmarking.metrics import capture_memory_snapshot, SystemSnapshot

# Capture memory usage
snapshot: SystemSnapshot = capture_memory_snapshot()
print(f"RSS: {snapshot.rss_mb} MB")
print(f"VMS: {snapshot.vms_mb} MB")
```

**Features**:
- `rss_mb`: Resident Set Size in megabytes (actual physical memory)
- `vms_mb`: Virtual Memory Size in megabytes (total memory allocated)

Memory snapshots are automatically captured and included in benchmark records.

---

## 3. Calculate Tokens Per Second

**File**: [benchmarking/metrics.py](ollama_bench/benchmarking/metrics.py)

Two ways to calculate tokens per second:

### Method 1: Automatic (via GenerationResult)
```python
from models.model_manager import GenerationResult

result: GenerationResult = model.generate(prompt)
tokens_per_sec = result.tokens_per_second  # Returns float or None
```

### Method 2: Manual Calculation
```python
from benchmarking.metrics import calculate_tokens_per_second

tps = calculate_tokens_per_second(total_tokens=150, latency_seconds=2.5)
# Returns: 60.0 tokens/second

# Handles edge cases:
tps = calculate_tokens_per_second(total_tokens=150, latency_seconds=0)
# Returns: None (invalid latency)
```

**Formula**: `tokens_per_second = total_tokens / latency_seconds`

---

## 4. Save Benchmark Results to CSV with pandas

**File**: [results/logger.py](ollama_bench/results/logger.py)

The `write_records_to_csv()` function now supports both stdlib csv and pandas:

### Method 1: Using pandas (recommended for large datasets)
```python
from results.logger import write_records_to_csv
from benchmarking.metrics import BenchmarkRecord

records = [
    record1.to_dict(),
    record2.to_dict(),
]

csv_path = write_records_to_csv(
    records,
    "results/benchmark_results.csv",
    use_pandas=True  # Enable pandas mode
)
```

### Method 2: Using stdlib csv (default)
```python
csv_path = write_records_to_csv(
    records,
    "results/benchmark_results.csv",
    use_pandas=False  # Default behavior
)
```

### Method 3: With Custom Column Order
```python
field_order = ["model", "prompt", "temperature", "tokens_per_second", "rss_mb"]
csv_path = write_records_to_csv(
    records,
    "results/benchmark_results.csv",
    field_order=field_order,
    use_pandas=True
)
```

**Dependencies**: pandas is now included in `requirements.txt` (pandas>=2.0.0)

---

## 5. Retry Logic for JSON Validation

**File**: [assistant/retry_logic.py](ollama_bench/assistant/retry_logic.py)

The `enforce_schema_with_retry()` function automatically retries inference if JSON validation fails:

```python
from assistant.retry_logic import enforce_schema_with_retry, ValidationResult
from assistant.schema import AssistantResponse

result: ValidationResult[AssistantResponse] = enforce_schema_with_retry(
    generate_fn=lambda: model.generate(prompt),
    model_cls=AssistantResponse
)

if result.ok:
    response = result.parsed
    print(f"Succeeded in {result.attempts} attempt(s)")
else:
    print(f"Failed after {result.attempts} attempts: {result.error}")
```

**How it works**:
1. **First attempt**: Calls `generate_fn()` and validates response against schema
2. **On failure**: Calls `generate_fn()` again (second attempt)
3. **Result**: Returns `ValidationResult` with:
   - `parsed`: The validated Pydantic model (or None)
   - `error`: Exception if both attempts failed
   - `attempts`: Number of attempts made (1 or 2)
   - `ok`: Boolean property indicating success

**Validation checks**:
- JSON parsing (catches `json.JSONDecodeError`)
- Schema validation (catches `pydantic.ValidationError`)

---

## Usage Example: Complete Benchmark Flow

```python
from benchmarking.prompt_loader import load_prompts
from benchmarking.metrics import capture_memory_snapshot
from results.logger import write_records_to_csv, ensure_results_dir

# Load prompts from JSON
prompts = load_prompts("prompts.json")

# Run benchmarks
records = []
for prompt in prompts:
    memory_before = capture_memory_snapshot()
    
    # Run inference (with automatic retry on validation failure)
    result = model.generate(prompt)
    
    memory_after = capture_memory_snapshot()
    
    # Create benchmark record
    record = BenchmarkRecord.from_result(
        result,
        snapshot=memory_after,
        schema_ok=True
    )
    records.append(record.to_dict())

# Save results to CSV using pandas
ensure_results_dir("results")
write_records_to_csv(
    records,
    "results/benchmark_results.csv",
    use_pandas=True
)
```

---

## Summary of Changes

| Feature | File | Function | Status |
|---------|------|----------|--------|
| Load JSON prompts | `benchmarking/prompt_loader.py` | `load_prompts()` | ✅ Enhanced |
| Measure memory usage | `benchmarking/metrics.py` | `capture_memory_snapshot()` | ✅ Existing |
| Calculate tokens/sec | `benchmarking/metrics.py` | `calculate_tokens_per_second()` | ✅ Added |
| Save to CSV (pandas) | `results/logger.py` | `write_records_to_csv()` | ✅ Enhanced |
| Retry on validation fail | `assistant/retry_logic.py` | `enforce_schema_with_retry()` | ✅ Existing |
| Dependencies | `requirements.txt` | pandas | ✅ Added |
| Sample data | `prompts.json` | Sample prompts | ✅ Created |

All implementations follow the existing code style and include comprehensive docstrings.
