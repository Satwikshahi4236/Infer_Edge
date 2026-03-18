"""Ollama Benchmarking Project.

This project benchmarks local language models served by Ollama, measuring:
- time to first token (TTFT)
- total latency
- throughput (tokens/sec)
- memory usage (best-effort)

It also supports schema-enforced JSON outputs using Pydantic with single-retry logic.
"""

