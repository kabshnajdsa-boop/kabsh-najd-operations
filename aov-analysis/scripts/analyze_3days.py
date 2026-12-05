#!/usr/bin/env python3
"""Order-level analysis for 2026-12-02..04 (Salla orders_list). Outputs output/30_3days.json"""
import json, glob, os, re, statistics as st
from collections import Counter, defaultdict
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = {'canceled', 'deleted', 'payment_pending', 'request_quote'}
REP = {'completed', 'delivering', 'delivered', 'in_progress'}  # statuses Salla reports already count
O = defaultdict(list)
for f in glob.glob(os.path.join(root, 'data', 'orders_dec', '*.json')):
    d = json.load(open(f)); O[d['day']] += d['orders']
def band(x):
    for lim, lab in ((300, 'a <300'), (500, 'b 300-499'), (700, 'c 500-699'), (800, 'd 700-799'), (1000, 'e 800-999')):
        if x < lim: return lab
    return 'f 1000+'
def src(s):
    if s in ('dashboard', 'merchant-dashboard'): return 'manual'
    if s in ('store', 'complete_order', 'buy_as_gift', 'buy_now', 'reorder'): return 'website'
    if s and ('mobile' in s or 'mini' in s): return 'app'
    if s == 'api': return 'api'
    return 'other'
def fam(n):
    if re.search('مع الرز|مفطح', n): return 'cooked_rice'
    if 'الجوهر' in n: return 'jawhar'
    if 'بوكسين' in n: return 'two_box'
    if re.search('5 أو 8 أو 14', n): return 'box_558_14'
    if re.search('بوكس|مكس|box', n, re.I): return 'box_other'
    if re.search('حاشي|عجل', n): return 'camel_veal'
    if re.search('خروف|جذع|لباني|هرفي|رفيدي|سواكني|ناهي|نعيمي', n): return 'sheep'
    return 'small_cuts'
res = {}
for day in sorted(O):
    A = O[day]; Q = [o for o in A if o['status_slug'] not in EX]; R = [o for o in Q if o['status_slug'] in REP]
    t = sorted(o['total'] for o in Q); rt = [o['total'] for o in R]
    by = defaultdict(list)
    for o in Q: by[src(o['source'])].append(o['total'])
    lead = Counter(); famv = defaultdict(list)
    for o in Q:
        fs = [fam(i['name']) for i in o['items']]
        f0 = fs[0] if len(set(fs)) == 1 else ('mixed')
        famv[f0].append(o['total'])
    UR = [o['total'] for o in Q if o['status_slug'] == 'under_review']
    lost = [o for o in A if o['status_slug'] in ('canceled', 'payment_pending')]
    res[day] = {
        'all': len(A), 'status': dict(Counter(o['status_slug'] for o in A)),
        'qualified': len(Q), 'aov_full': round(sum(t)/len(t), 1), 'median': st.median(t),
        'report_like_n': len(R), 'aov_report_like': round(sum(rt)/len(rt), 1),
        'under_review_n': len(UR), 'under_review_aov': round(sum(UR)/len(UR), 1) if UR else None,
        'bands': dict(sorted(Counter(band(x) for x in t).items())),
        'share_lt500': round(sum(x < 500 for x in t)/len(t), 3), 'n_1000plus': sum(x >= 1000 for x in t), 'share_1000plus': round(sum(x >= 1000 for x in t)/len(t), 3),
        'single_line_share': round(sum(len(o['items']) == 1 for o in Q)/len(Q), 3), 'lines_per_order': round(sum(len(o['items']) for o in Q)/len(Q), 3),
        'channels': {k: [len(v), round(sum(v)/len(v), 1), sum(x >= 1000 for x in v)] for k, v in sorted(by.items())},
        'families': {k: [len(v), round(sum(v)/len(v), 1)] for k, v in sorted(famv.items(), key=lambda kv: -len(kv[1]))},
        'box558_396': sum(1 for o in Q if len(o['items']) == 1 and '5 أو 8 أو 14' in o['items'][0]['name'] and o['total'] < 420),
        'lost_n': len(lost), 'lost_value': round(sum(o['total'] for o in lost)), 'lost_800plus': sorted([round(o['total']) for o in lost if o['total'] >= 800], reverse=True),
        'lost_by_status': dict(Counter(o['status_slug'] for o in lost)),
        'pay_waiting_manual': sum(1 for o in lost if o['payment_method'] == 'waiting'),
        'new_account_share': round(sum(1 for o in Q if o['cust_created'] and o['cust_created'][:10] >= o['created_at'][:10])/len(Q), 3),
        'top_items': Counter(i['name'] for o in Q for i in o['items']).most_common(12),
        'hours': dict(sorted(Counter(int(o['created_at'][11:13])//6*6 for o in Q).items())),
    }
# combined Dec 3+4
C = [o for d in ('2026-12-03', '2026-12-04') for o in O[d] if o['status_slug'] not in EX]
res['dec3_4'] = {'qualified': len(C), 'aov_full': round(sum(o['total'] for o in C)/len(C), 1)}
json.dump(res, open(os.path.join(root, 'output', '30_3days.json'), 'w'), ensure_ascii=False, indent=1)
for day, r in res.items():
    print('=====', day); print(json.dumps({k: v for k, v in r.items() if k != 'top_items'}, ensure_ascii=False))
    if 'top_items' in r: print(' top:', [(n[:28], c) for n, c in r['top_items']])
