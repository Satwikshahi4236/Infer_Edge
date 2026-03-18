"""CSV logger for benchmark runs."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, List, Mapping, Sequence

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False


def ensure_results_dir(base_dir: str | Path) -> Path:
    """Ensure that the base results directory exists and return it."""

    p = Path(base_dir)
    p.mkdir(parents=True, exist_ok=True)
    return p


def write_records_to_csv(
    records: Iterable[Mapping[str, object]],
    csv_path: str | Path,
    field_order: Sequence[str] | None = None,
    use_pandas: bool = False,
) -> Path:
    """Write an iterable of mapping-like records to a CSV file.

    If `field_order` is not provided, the header is inferred from the first record.
    
    Args:
        records: Iterable of mapping-like records (dicts).
        csv_path: Path where the CSV file will be written.
        field_order: Optional sequence of field names to control column order.
        use_pandas: If True, uses pandas to write the CSV (requires pandas installed).
        
    Returns:
        Path to the written CSV file.
    """

    records_list: List[Mapping[str, object]] = list(records)
    if not records_list:
        raise ValueError("No benchmark records supplied for CSV export.")

    if field_order is None:
        # Preserve insertion order of keys from the first record.
        field_order = list(records_list[0].keys())

    p = Path(csv_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    if use_pandas:
        return _write_records_to_csv_pandas(records_list, p, field_order)
    else:
        return _write_records_to_csv_stdlib(records_list, p, field_order)


def _write_records_to_csv_stdlib(
    records_list: List[Mapping[str, object]],
    csv_path: Path,
    field_order: Sequence[str],
) -> Path:
    """Write records to CSV using the stdlib csv module."""
    
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(field_order))
        writer.writeheader()
        for row in records_list:
            writer.writerow(row)
    
    return csv_path


def _write_records_to_csv_pandas(
    records_list: List[Mapping[str, object]],
    csv_path: Path,
    field_order: Sequence[str],
) -> Path:
    """Write records to CSV using pandas DataFrame.
    
    Raises:
        ImportError: If pandas is not installed.
    """
    
    if not HAS_PANDAS:
        raise ImportError(
            "pandas is required to use use_pandas=True. "
            "Install it with: pip install pandas"
        )
    
    df = pd.DataFrame(records_list)
    # Reorder columns according to field_order, adding any missing columns at the end
    cols = [col for col in field_order if col in df.columns]
    cols.extend([col for col in df.columns if col not in field_order])
    df = df[cols]
    
    df.to_csv(csv_path, index=False, encoding="utf-8")
    return csv_path

