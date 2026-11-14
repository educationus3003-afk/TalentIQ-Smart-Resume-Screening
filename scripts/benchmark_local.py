"""Repeatable local, synthetic-only extraction+ranking latency measurement.

Reports *this machine's* numbers, never claims Railway latency or real hiring
performance. Start with: python scripts/benchmark_local.py --runs 30
"""
import argparse
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
# Import the pure processing module without booting Flask or a database.
import importlib.util
spec = importlib.util.spec_from_file_location('talentiq_screening_bench', ROOT / 'app' / 'services' / 'screening.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
parse_resume, screen_resumes = module.parse_resume, module.screen_resumes

JOB = ("We are recruiting a Data Analyst. Relevant work: Python, SQL, pandas, "
       "Excel, Power BI, dashboards, statistics, communication, stakeholder reports.")


def run_benchmark(runs=30):
    if runs < 5:
        raise ValueError('Run at least five repetitions.')
    docs = [(p.name, p.read_bytes()) for p in sorted((ROOT / 'sample_data').glob('Candidate_*.docx'))]
    if len(docs) < 2:
        raise FileNotFoundError('Expected at least two synthetic candidate .docx files.')
    elapsed = []
    for _ in range(runs):
        start = time.perf_counter()
        text = [(name, parse_resume(name, data)) for name, data in docs]
        candidates = screen_resumes(JOB, text)
        if len(candidates) != len(docs):
            raise RuntimeError('The screening did not return one candidate per document.')
        elapsed.append((time.perf_counter()-start)*1000)
    sorted_ms = sorted(elapsed)
    p95 = sorted_ms[max(0, int(0.95*(len(sorted_ms)-1)))]
    return {
        'date_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Local synthetic DOCX extraction + TF-IDF relevance (not Railway end-to-end HTTP)',
        'python': platform.python_version(),
        'system': platform.system(),
        'architecture': platform.machine(),
        'resume_count_per_batch': len(docs),
        'repeat_batches': runs,
        'median_batch_ms': round(statistics.median(elapsed), 2),
        'p95_batch_ms': round(p95, 2),
        'median_per_resume_ms_amortized': round(statistics.median(elapsed)/len(docs), 2),
        'notes': 'This benchmark does not validate the proposed <5 seconds/real CV target on Railway. Test there separately.',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--runs', type=int, default=30)
    parser.add_argument('--out', default='ml/local_latency_results.json')
    args = parser.parse_args()
    result = run_benchmark(args.runs)
    path = ROOT / args.out
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
