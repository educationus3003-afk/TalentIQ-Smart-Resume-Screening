"""Offline group fairness audit on CONSENTED, labeled evaluation data.

This deliberately does not infer demographics from a resume and does not claim
that redaction by itself proves fairness. Input requires protected-group labels,
qualified ground truth, and a separately validated selection decision. All
rates are aggregate. Do not use automated hiring decisions as ground truth.
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def _binary(x, field):
    if x in (0, '0', False):
        return 0
    if x in (1, '1', True):
        return 1
    raise ValueError(f'{field} must be 0 or 1, got {x!r}')


def evaluate(rows, min_group_size=20):
    groups = defaultdict(lambda: {'n': 0, 'selected': 0, 'qualified': 0, 'selected_qualified': 0})
    for r in rows:
        group = str(r['group']).strip()
        if not group:
            raise ValueError('Group cannot be blank.')
        selected = _binary(r['selected'], 'selected')
        qualified = _binary(r['qualified'], 'qualified')
        agg = groups[group]
        agg['n'] += 1
        agg['selected'] += selected
        agg['qualified'] += qualified
        agg['selected_qualified'] += int(selected and qualified)
    if len(groups) < 2:
        raise ValueError('At least two groups are required for an across-group audit.')
    metrics = {}
    for name, values in sorted(groups.items()):
        n, qualified = values['n'], values['qualified']
        metrics[name] = dict(values, selection_rate=round(values['selected']/n, 4),
                             true_positive_rate=round(values['selected_qualified']/qualified, 4) if qualified else None)
    selection = [m['selection_rate'] for m in metrics.values()]
    tprs = [m['true_positive_rate'] for m in metrics.values()]
    return {
        'groups': metrics,
        'demographic_parity_difference': round(max(selection)-min(selection), 4),
        'equal_opportunity_difference': round(max(tprs)-min(tprs), 4) if all(x is not None for x in tprs) else None,
        'warnings': ([f'At least one group has fewer than {min_group_size} records; estimates can be unstable.']
                     if any(m['n'] < min_group_size for m in metrics.values()) else []),
        'note': 'These audit metrics describe the supplied labeled sample only. They are not proof of legal compliance or unbiased hiring.',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Evaluate demographic parity and equal opportunity on consented audit data')
    parser.add_argument('--csv', required=True, help='CSV columns: group,qualified,selected')
    parser.add_argument('--out', help='Output JSON path; leave blank to print')
    args = parser.parse_args()
    with open(args.csv, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if not {'group', 'qualified', 'selected'}.issubset(reader.fieldnames or []):
            parser.error('CSV must include group,qualified,selected columns')
        metrics = evaluate(reader)
    result = json.dumps(metrics, indent=2)
    if args.out:
        Path(args.out).write_text(result, encoding='utf-8')
    else:
        print(result)
