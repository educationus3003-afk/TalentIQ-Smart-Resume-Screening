"""Inspect a labeled resume CSV without printing any personal resume text.

Usage:
  python scripts/check_dataset.py --csv data/raw/Resume.csv --text-column Resume_str
"""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path
import pandas as pd


def report_dataset(path: str, text_column: str, label_column: str = 'Category') -> dict:
    filepath = Path(path)
    if not filepath.is_file():
        raise FileNotFoundError(f'CSV not found: {filepath}. Download it from the official Kaggle dataset page first.')
    df = pd.read_csv(filepath)
    required = [text_column, label_column]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f'Missing required columns {missing}; available columns: {list(df.columns)}')
    frame = df[required].copy()
    empty_mask = frame[text_column].isna() | frame[label_column].isna() | frame[text_column].astype(str).str.strip().eq('') | frame[label_column].astype(str).str.strip().eq('')
    valid = frame.loc[~empty_mask].copy()
    duplicate_count = int(valid[text_column].astype(str).duplicated().sum())
    counts = valid[label_column].astype(str).value_counts().sort_index()
    return {
        'file': filepath.name,
        'sha256': hashlib.sha256(filepath.read_bytes()).hexdigest(),
        'total_rows': int(len(df)),
        'valid_rows': int(len(valid)),
        'empty_or_missing_rows': int(empty_mask.sum()),
        'duplicate_resume_texts': duplicate_count,
        'distinct_resume_texts': int(len(valid) - duplicate_count),
        'categories': int(len(counts)),
        'category_counts': {str(k): int(v) for k, v in counts.items()},
        'warning': 'Dataset categories are not candidate-job suitability labels. Do not use for hiring decisions.'
    }


if __name__ == '__main__':
    import json
    p = argparse.ArgumentParser(description='Check labeled resume dataset shape and duplicate counts')
    p.add_argument('--csv', required=True)
    p.add_argument('--text-column', default='Resume_str')
    p.add_argument('--label-column', default='Category')
    a = p.parse_args()
    print(json.dumps(report_dataset(a.csv, a.text_column, a.label_column), indent=2))
