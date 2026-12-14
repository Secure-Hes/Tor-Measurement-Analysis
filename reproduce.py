"""Offline concentration analysis for the public aggregated Tor workbooks."""
import argparse
import csv
import math
import sys
from pathlib import Path

import pandas as pd

DEFAULT_FILES = ('tor0datset.xlsx', 'tor1dataset.xlsx', 'tor2dataset.xlsx')
ROLES = (('guard', 'count'), ('middle', 'count.1'), ('exit', 'count.2'))
PERCENTILES = (1, 5, 10, 20)


def gini(counts):
    """Gini coefficient for nonnegative observations with positive total."""
    values = sorted(float(v) for v in counts)
    n = len(values)
    if not n or any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError('Gini requires finite nonnegative observations')
    total = math.fsum(values)
    if total <= 0:
        raise ValueError('Gini requires a positive total')
    return math.fsum((2 * i - n - 1) * v for i, v in enumerate(values, 1)) / (n * total)


def analyze_frame(frame, source):
    rows = []
    for role, count_col in ROLES:
        columns = [f'{role}_fingerprint', count_col, f'{role}_weight']
        missing = [col for col in columns if col not in frame.columns]
        if missing:
            raise ValueError(f'{source}: missing {role} columns: {missing}')
        data = frame[columns].copy()
        data.columns = ['fingerprint', 'count', 'weight']
        for col in ('count', 'weight'):
            data[col] = pd.to_numeric(data[col], errors='coerce')
        valid = (data['fingerprint'].notna() &
                 data['fingerprint'].astype(str).str.strip().ne('') &
                 data['count'].map(math.isfinite) & data['weight'].map(math.isfinite) &
                 data['count'].gt(0) & data['weight'].gt(0))
        clean = data.loc[valid].sort_values('weight', ascending=False, kind='stable')
        n = len(clean)
        if n == 0:
            raise ValueError(f'{source}: no valid {role} observations')
        total = math.fsum(clean['count'])
        result = dict(workbook=str(source), role=role, observed_rows=n,
                      excluded_rows=len(data) - n, selections=total,
                      gini=gini(clean['count']))
        for p in PERCENTILES:
            k = math.ceil(n * p / 100)
            result[f'top_weight_{p}pct_share'] = math.fsum(clean['count'].iloc[:k]) / total
        rows.append(result)
    return rows


def analyze_workbook(path):
    return analyze_frame(pd.read_excel(path, engine='openpyxl'), Path(path).name)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbooks', nargs='*', help='Excel workbooks (defaults to repository data)')
    parser.add_argument('--output', type=Path, help='CSV destination (default: stdout)')
    args = parser.parse_args(argv)
    paths = args.workbooks or [Path(__file__).resolve().parent / name for name in DEFAULT_FILES]
    try:
        rows = [row for path in paths for row in analyze_workbook(path)]
        if args.output:
            with args.output.open('w', newline='', encoding='utf-8') as out:
                writer = csv.DictWriter(out, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        else:
            writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError, ImportError) as exc:
        parser.exit(1, f'Analysis failed: {exc}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
