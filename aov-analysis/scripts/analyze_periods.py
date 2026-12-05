#!/usr/bin/env python3
"""Compare P1 = 2026-11-28..12-02 vs P2 = 2026-12-03..12-05 (Dec 5 partial). Order level, dedup by order_id."""
import json, glob, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decompose import decompose
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = {'canceled', 'deleted', 'payment_pending', 'request_quote'}
seen = {}; daymax = {}
for f in glob.glob(os.path.join(root, 'data', 'orders_dec', '*.json')):
    d = json.load(open(f))
    for o in d['orders']: seen[o['order_id']] = o
O = defaultdict(list)
for o in seen.values(): O[o['created_at'][:10]].append(o)
P1 = ['2026-11-28', '2026-11-29', '2026-11-30', '2026-12-01', '2026-12-02']; P2 = ['2026-12-03', '2026-12-04', '2026-12-05']
def band(x): return 'a <500' if x < 500 else 'b 500-799' if x < 800 else 'c 800-999' if x < 1000 else 'd 1000+'
def src(s):
    if s in ('dashboard', 'merchant-dashboard'): return 'manual'
    if s in ('store', 'complete_order', 'buy_as_gift', 'buy_now', 'reorder'): return 'website'
    if s and ('mobile' in s or 'mini' in s): return 'app'
    if s == 'api': return 'api'
    return 'other'
def fam(o):
    fs = set()
    for i in o['items']:
        n = i['name']
        if re.search('مع الرز|مفطح', n): fs.add('cooked_rice')
        elif 'الجوهر' in n: fs.add('jawhar')
        elif 'بوكسين' in n: fs.add('two_box')
        elif '5 أو 8 أو 14' in n: fs.add('box_5_8_14')
        elif re.search('بوكس|مكس|box', n, re.I): fs.add('box_other')
        elif re.search('حاشي|عجل', n): fs.add('camel_veal')
        elif re.search('خروف|جذع|لباني|هرفي|رفيدي|سواكني|ناهي|نعيمي', n): fs.add('sheep')
        else: fs.add('small_cuts')
    return fs.pop() if len(fs) == 1 else 'mixed'
def stats(days):
    A = [o for d in days for o in O[d]]; Q = [o for o in A if o['status_slug'] not in EX]
    t = [o['total'] for o in Q]; S = sum(t); N = len(Q)
    canc = [o for o in A if o['status_slug'] in ('canceled', 'payment_pending')]
    return dict(all=len(A), q=N, sales=round(S), aov=round(S/N, 1), lt500=round(sum(x < 500 for x in t)/N, 3), ge1000=round(sum(x >= 1000 for x in t)/N, 3),
                ge800=round(sum(x >= 800 for x in t)/N, 3), single=round(sum(len(o['items']) == 1 for o in Q)/N, 3), lines=round(sum(len(o['items']) for o in Q)/N, 3),
                cancel_n=len(canc), cancel_rate=round(len(canc)/len(A), 3), cancel_value=round(sum(o['total'] for o in canc)),
                cancel_800=sum(1 for o in canc if o['total'] >= 800), cancel_800_value=round(sum(o['total'] for o in canc if o['total'] >= 800)),
                cancel_waiting=sum(1 for o in canc if o['payment_method'] == 'waiting'),
                cancel_manual=sum(1 for o in canc if src(o['source']) == 'manual'),
                new_acct=round(sum(1 for o in Q if o['cust_created'] and o['cust_created'][:10] >= o['created_at'][:10])/N, 3))
res = {'p1': stats(P1), 'p2': stats(P2), 'p2_full_days': stats(P2[:2]), 'daily': {d: stats([d]) for d in P1 + P2}}
def seg(days, key):
    r = defaultdict(lambda: [0, 0.0])
    for d in days:
        for o in O[d]:
            if o['status_slug'] in EX: continue
            k = key(o); r[k][0] += 1; r[k][1] += o['total']
    return r
for name, key in (('band', lambda o: band(o['total'])), ('channel', lambda o: src(o['source'])), ('family', fam)):
    a, b = seg(P1, key), seg(P2, key); ks = sorted(set(a) | set(b))
    rows, A0, A1, M, V = decompose([(k, a[k][0], a[k][1], b[k][0], b[k][1]) for k in ks])
    res['decomp_' + name] = {'aov0': round(A0, 1), 'aov1': round(A1, 1), 'mix': round(M, 1), 'within': round(V, 1), 'rows': rows}
# items share per order
def item_share(days, pat):
    Q = [o for d in days for o in O[d] if o['status_slug'] not in EX]
    return round(sum(1 for o in Q if any(re.search(pat, i['name']) for i in o['items']))/len(Q), 3)
res['share_orders_with'] = {k: [item_share(P1, p), item_share(P2, p)] for k, p in {'two_box': 'بوكسين', 'jawhar': 'الجوهر', 'whole_carcass': 'ذبيحة كاملة|خروف حري|سواكني|جذع كامل|ناهي', 'addons': 'مفروم|كبدة|برجر|مشكل'}.items()}
# what-if: P2 cancellations >=800 completed
A2 = [o for d in P2 for o in O[d]]; Q2 = [o for o in A2 if o['status_slug'] not in EX]
L = [o for o in A2 if o['status_slug'] in ('canceled', 'payment_pending') and o['total'] >= 800]
res['whatif_p2_big_cancels_completed'] = round((sum(o['total'] for o in Q2)+sum(o['total'] for o in L))/(len(Q2)+len(L)), 1)
res['dec5_orders_seen'] = len(O['2026-12-05'])
json.dump(res, open(os.path.join(root, 'output', '40_periods_p1_p2.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'daily'}, ensure_ascii=False, indent=0))
for d, s in res['daily'].items(): print(d, s['q'], s['aov'], 'lt500', s['lt500'], '1000+', s['ge1000'], 'cancel', s['cancel_rate'], s['cancel_800'])
