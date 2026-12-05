#!/usr/bin/env python3
"""Ingest saved Salla orders_list tool-result files: day from order dates, page from pagination.
Usage: python3 -I scripts/ingest_generic.py <out_subdir> <file>..."""
import json, sys, os, subprocess
here = os.path.dirname(os.path.abspath(__file__)); sub = sys.argv[1]
for f in sys.argv[2:]:
    d = json.load(open(f)); sc = d['data'].get('structuredContent')
    if sc is None or 'pagination' not in sc: print('skip', f[-30:]); continue
    days = {o['date']['date'][:10] for o in sc['data']}
    day = min(days); pg = sc['pagination']['currentPage']
    subprocess.run([sys.executable, '-I', os.path.join(here, 'extract_orders_page.py'), f, day, str(pg)],
                   env=dict(os.environ, ORDERS_DIR=sub), check=True, stdout=subprocess.DEVNULL)
    print(day, pg, len(sc['data']), 'total', sc['pagination']['total'])
