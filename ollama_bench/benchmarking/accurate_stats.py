"""Accurate model statistics and comparison calculations.

Provides utilities for computing accurate performance metrics,
especially for comparing Llama models with other models.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np


@dataclass
class ModelStats:
    """Comprehensive statistics for a single model."""

    model_name: str
    total_runs: int
    avg_tokens_per_sec: float
    std_tokens_per_sec: float
    min_tokens_per_sec: float
    max_tokens_per_sec: float
    
    avg_latency_s: float
    std_latency_s: float
    min_latency_s: float
    max_latency_s: float
    
    avg_memory_mb: float
    std_memory_mb: float
    min_memory_mb: float
    max_memory_mb: float
    
    schema_success_rate: Optional[float] = None
    avg_prompt_tokens: Optional[float] = None
    avg_completion_tokens: Optional[float] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "model": self.model_name,
            "total_runs": self.total_runs,
            "avg_throughput_t_s": f"{self.avg_tokens_per_sec:.2f}",
            "throughput_std": f"{self.std_tokens_per_sec:.2f}",
            "throughput_range": f"{self.min_tokens_per_sec:.2f}-{self.max_tokens_per_sec:.2f}",
            "avg_latency_s": f"{self.avg_latency_s:.2f}",
            "latency_std": f"{self.std_latency_s:.2f}",
            "latency_range": f"{self.min_latency_s:.2f}-{self.max_latency_s:.2f}",
            "avg_memory_mb": f"{self.avg_memory_mb:.1f}",
            "memory_std": f"{self.std_memory_mb:.1f}",
            "memory_range": f"{self.min_memory_mb:.1f}-{self.max_memory_mb:.1f}",
            "schema_success_rate": f"{self.schema_success_rate*100:.1f}%" if self.schema_success_rate is not None else "N/A",
            "avg_prompt_tokens": f"{self.avg_prompt_tokens:.0f}" if self.avg_prompt_tokens is not None else "N/A",
            "avg_completion_tokens": f"{self.avg_completion_tokens:.0f}" if self.avg_completion_tokens is not None else "N/A",
        }


@dataclass
class ComparisonResult:
    """Comparison result between models."""

    baseline_model: str
    comparison_model: str
    
    # Relative performance metrics (in percentage)
    throughput_diff_pct: float  # positive = faster
    latency_diff_pct: float     # positive = slower
    memory_diff_pct: float      # positive = more memory
    
    # Absolute differences
    throughput_diff_abs: float
    latency_diff_abs: float
    memory_diff_abs: float
    
    winner_throughput: str      # better throughput
    winner_latency: str         # better latency
    winner_memory: str          # better memory usage
    
    def summary(self) -> str:
        """Generate human-readable summary."""
        return f"""
Model Comparison: {self.baseline_model} vs {self.comparison_model}

Throughput ({self.winner_throughput} wins):
  - Difference: {self.throughput_diff_pct:+.1f}% ({self.throughput_diff_abs:+.2f} t/s)

Latency ({self.winner_latency} wins):
  - Difference: {self.latency_diff_pct:+.1f}% ({self.latency_diff_abs:+.2f}s)

Memory ({self.winner_memory} wins):
  - Difference: {self.memory_diff_pct:+.1f}% ({self.memory_diff_abs:+.1f}MB)
        """.strip()


class AccurateStatsCalculator:
    """Calculator for accurate model statistics from benchmark data."""
    
    def __init__(self, data: pd.DataFrame):
        """Initialize with benchmark data."""
        self.data = data.copy()
        self._validate_data()
    
    def _validate_data(self) -> None:
        """Validate that required columns exist."""
        required_cols = [
            "model", "tokens_per_second", "total_latency_s", "rss_mb"
        ]
        missing = [col for col in required_cols if col not in self.data.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
    
    def get_model_stats(self, model_name: str) -> Optional[ModelStats]:
        """Get comprehensive stats for a single model."""
        model_data = self.data[self.data["model"] == model_name]
        
        if model_data.empty:
            return None
        
        # Filter out NaN values for each metric
        throughput_data = model_data["tokens_per_second"].dropna()
        latency_data = model_data["total_latency_s"].dropna()
        memory_data = model_data["rss_mb"].dropna()
        
        # Schema success rate (if available)
        schema_success_rate = None
        if "schema_ok" in model_data.columns:
            schema_ok_data = model_data["schema_ok"].dropna()
            if not schema_ok_data.empty:
                schema_success_rate = schema_ok_data.sum() / len(schema_ok_data)
        
        # Average tokens
        avg_prompt_tokens = None
        if "prompt_tokens" in model_data.columns:
            prompt_data = model_data["prompt_tokens"].dropna()
            if not prompt_data.empty:
                avg_prompt_tokens = prompt_data.mean()
        
        avg_completion_tokens = None
        if "completion_tokens" in model_data.columns:
            completion_data = model_data["completion_tokens"].dropna()
            if not completion_data.empty:
                avg_completion_tokens = completion_data.mean()
        
        return ModelStats(
            model_name=model_name,
            total_runs=len(model_data),
            avg_tokens_per_sec=throughput_data.mean() if not throughput_data.empty else 0.0,
            std_tokens_per_sec=throughput_data.std() if not throughput_data.empty else 0.0,
            min_tokens_per_sec=throughput_data.min() if not throughput_data.empty else 0.0,
            max_tokens_per_sec=throughput_data.max() if not throughput_data.empty else 0.0,
            
            avg_latency_s=latency_data.mean() if not latency_data.empty else 0.0,
            std_latency_s=latency_data.std() if not latency_data.empty else 0.0,
            min_latency_s=latency_data.min() if not latency_data.empty else 0.0,
            max_latency_s=latency_data.max() if not latency_data.empty else 0.0,
            
            avg_memory_mb=memory_data.mean() if not memory_data.empty else 0.0,
            std_memory_mb=memory_data.std() if not memory_data.empty else 0.0,
            min_memory_mb=memory_data.min() if not memory_data.empty else 0.0,
            max_memory_mb=memory_data.max() if not memory_data.empty else 0.0,
            
            schema_success_rate=schema_success_rate,
            avg_prompt_tokens=avg_prompt_tokens,
            avg_completion_tokens=avg_completion_tokens,
        )
    
    def get_all_models_stats(self) -> Dict[str, ModelStats]:
        """Get stats for all models in dataset."""
        stats_dict = {}
        for model in self.data["model"].unique():
            stats = self.get_model_stats(model)
            if stats:
                stats_dict[model] = stats
        return stats_dict
    
    def compare_models(
        self, 
        model_a: str, 
        model_b: str
    ) -> Optional[ComparisonResult]:
        """Compare two models and return detailed comparison."""
        stats_a = self.get_model_stats(model_a)
        stats_b = self.get_model_stats(model_b)
        
        if stats_a is None or stats_b is None:
            return None
        
        # Throughput comparison (higher is better)
        throughput_diff_pct = (
            (stats_a.avg_tokens_per_sec - stats_b.avg_tokens_per_sec) / 
            stats_b.avg_tokens_per_sec * 100
        ) if stats_b.avg_tokens_per_sec > 0 else 0.0
        
        throughput_diff_abs = (
            stats_a.avg_tokens_per_sec - stats_b.avg_tokens_per_sec
        )
        
        # Latency comparison (lower is better, so we invert the perspective)
        latency_diff_pct = (
            (stats_b.avg_latency_s - stats_a.avg_latency_s) / 
            stats_b.avg_latency_s * 100
        ) if stats_b.avg_latency_s > 0 else 0.0
        
        latency_diff_abs = (
            stats_a.avg_latency_s - stats_b.avg_latency_s
        )
        
        # Memory comparison (lower is better, so we invert the perspective)
        memory_diff_pct = (
            (stats_b.avg_memory_mb - stats_a.avg_memory_mb) / 
            stats_b.avg_memory_mb * 100
        ) if stats_b.avg_memory_mb > 0 else 0.0
        
        memory_diff_abs = (
            stats_a.avg_memory_mb - stats_b.avg_memory_mb
        )
        
        # Determine winners
        winner_throughput = model_a if throughput_diff_abs > 0 else model_b
        winner_latency = model_a if latency_diff_abs < 0 else model_b
        winner_memory = model_a if memory_diff_abs < 0 else model_b
        
        return ComparisonResult(
            baseline_model=model_a,
            comparison_model=model_b,
            throughput_diff_pct=throughput_diff_pct,
            latency_diff_pct=latency_diff_pct,
            memory_diff_pct=memory_diff_pct,
            throughput_diff_abs=throughput_diff_abs,
            latency_diff_abs=latency_diff_abs,
            memory_diff_abs=memory_diff_abs,
            winner_throughput=winner_throughput,
            winner_latency=winner_latency,
            winner_memory=winner_memory,
        )
    
    def get_llama_performance_summary(self) -> str:
        """Generate a summary of Llama model performance."""
        llama_models = [
            m for m in self.data["model"].unique() 
            if "llama" in m.lower()
        ]
        
        if not llama_models:
            return "No Llama models found in dataset."
        
        summary = "🦙 **Llama Model Performance Summary**\n\n"
        
        for llama_model in llama_models:
            stats = self.get_model_stats(llama_model)
            if stats:
                summary += f"**{llama_model}**\n"
                summary += f"- Throughput: {stats.avg_tokens_per_sec:.2f} ± {stats.std_tokens_per_sec:.2f} t/s\n"
                summary += f"- Latency: {stats.avg_latency_s:.2f} ± {stats.std_latency_s:.2f}s\n"
                summary += f"- Memory: {stats.avg_memory_mb:.1f} ± {stats.std_memory_mb:.1f} MB\n"
                summary += f"- Runs: {stats.total_runs}\n\n"
        
        return summary
    
    def rank_models_by_throughput(self) -> List[Tuple[str, float]]:
        """Rank all models by throughput (descending)."""
        stats = self.get_all_models_stats()
        ranked = sorted(
            stats.items(),
            key=lambda x: x[1].avg_tokens_per_sec,
            reverse=True
        )
        return [(name, s.avg_tokens_per_sec) for name, s in ranked]
    
    def rank_models_by_latency(self) -> List[Tuple[str, float]]:
        """Rank all models by latency (ascending - lower is better)."""
        stats = self.get_all_models_stats()
        ranked = sorted(
            stats.items(),
            key=lambda x: x[1].avg_latency_s
        )
        return [(name, s.avg_latency_s) for name, s in ranked]
    
    def rank_models_by_memory(self) -> List[Tuple[str, float]]:
        """Rank all models by memory usage (ascending - lower is better)."""
        stats = self.get_all_models_stats()
        ranked = sorted(
            stats.items(),
            key=lambda x: x[1].avg_memory_mb
        )
        return [(name, s.avg_memory_mb) for name, s in ranked]


__all__ = [
    "ModelStats",
    "ComparisonResult",
    "AccurateStatsCalculator",
]
