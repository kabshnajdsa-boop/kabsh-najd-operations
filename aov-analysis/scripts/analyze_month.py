#!/usr/bin/env python3
"""Full order-level analysis for 2026-12-01..14 (complete days). Output: output/50_month_dec.json
Qualified = not canceled/deleted/payment_pending/request_quote (includes under_review). Dedup by order_id."""
import json, glob, os, re, sys, statistics as st
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decompose import decompose
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = {'canceled', 'deleted', 'payment_pending', 'request_quote'}
seen = {}
for f in glob.glob(os.path.join(root, 'data', 'orders_dec', '*.json')):
    for o in json.load(open(f))['orders']: seen[o['order_id']] = o
DAYS = [f'2026-12-{d:02d}' for d in range(1, 15)]
A = [o for o in seen.values() if o['created_at'][:10] in DAYS]
Q = [o for o in A if o['status_slug'] not in EX]
def band(x): return 'a <500' if x < 500 else 'b 500-699' if x < 700 else 'c 700-799' if x < 800 else 'd 800-999' if x < 1000 else 'e 1000+'
def src(s):
    if s in ('dashboard', 'merchant-dashboard'): return 'manual'
    if s in ('store', 'complete_order', 'buy_as_gift', 'buy_now', 'reorder'): return 'website'
    if s and ('mobile' in s or 'mini' in s): return 'app'
    if s == 'api': return 'api'
    return 'other'
def fam_item(n):
    if re.search('مع الرز|مفطح', n): return 'cooked_rice'
    if 'الجوهر' in n: return 'jawhar'
    if 'بوكسين' in n: return 'two_box'
    if '5 أو 8 أو 14' in n: return 'box_5_8_14'
    if re.search('بوكس|مكس|box', n, re.I): return 'box_other'
    if re.search('حاشي|عجل', n): return 'camel_veal'
    if re.search('خروف|جذع|لباني|هرفي|رفيدي|سواكني|ناهي|نعيمي', n): return 'sheep'
    return 'small_cuts'
def fam(o):
    fs = {fam_item(i['name']) for i in o['items']}
    return fs.pop() if len(fs) == 1 else 'mixed'
ADDON = re.compile('مفروم|كبدة|برجر|مشكل|مكعبات|سلطة|رأس')
def S(orders):
    t = [o['total'] for o in orders]; n = len(t)
    if not n: return {}
    return dict(n=n, sales=round(sum(t)), aov=round(sum(t)/n, 1), median=round(st.median(t)),
                lt500=round(sum(x < 500 for x in t)/n, 3), b700_799=round(sum(700 <= x < 800 for x in t)/n, 3),
                ge800=round(sum(x >= 800 for x in t)/n, 3), ge1000=round(sum(x >= 1000 for x in t)/n, 3),
                single_line=round(sum(len(o['items']) == 1 for o in orders)/n, 3),
                with_addon=round(sum(any(ADDON.search(i['name']) for i in o['items']) for o in orders)/n, 3))
res = {'all_orders': len(A), 'qualified': S(Q)}
res['daily'] = {d: S([o for o in Q if o['created_at'][:10] == d]) | {'all': sum(o['created_at'][:10] == d for o in A)} for d in DAYS}
P = {'p_start_1_2': DAYS[:2], 'p_mid_3_7': DAYS[2:7], 'p_8_14': DAYS[7:]}
res['periods'] = {k: S([o for o in Q if o['created_at'][:10] in v]) for k, v in P.items()}
res['bands'] = {b: [sum(1 for o in Q if band(o['total']) == b), round(sum(o['total'] for o in Q if band(o['total']) == b))] for b in sorted({band(o['total']) for o in Q})}
by = defaultdict(list)
for o in Q: by[src(o['source'])].append(o)
res['channels'] = {k: S(v) for k, v in by.items()}
fb = defaultdict(list)
for o in Q: fb[fam(o)].append(o)
res['families'] = {k: S(v) for k, v in sorted(fb.items(), key=lambda kv: -len(kv[1]))}
pm = defaultdict(list)
for o in Q: pm[o['payment_method']].append(o)
res['payment'] = {k: S(v) for k, v in sorted(pm.items(), key=lambda kv: -len(kv[1]))}
# products: orders containing item, avg order value, and as single item
prod = defaultdict(list); single = defaultdict(list)
for o in Q:
    for nm in {i['name'] for i in o['items']}: prod[nm].append(o['total'])
    if len(o['items']) == 1 and o['items'][0]['qty'] == 1: single[o['items'][0]['name']].append(o['total'])
res['products_top'] = sorted([(k, len(v), round(sum(v)/len(v)), round(st.median(single[k])) if single[k] else None) for k, v in prod.items()], key=lambda r: -r[1])[:30]
res['lt500_products'] = Counter(i['name'] for o in Q if o['total'] < 500 for i in o['items']).most_common(15)
res['b700_799_products'] = Counter(i['name'] for o in Q if 700 <= o['total'] < 800 for i in o['items']).most_common(10)
# cancellations
C = [o for o in A if o['status_slug'] in ('canceled', 'payment_pending')]
res['cancel'] = dict(n=len(C), rate=round(len(C)/len(A), 3), value=round(sum(o['total'] for o in C)),
                     big_n=sum(o['total'] >= 800 for o in C), big_value=round(sum(o['total'] for o in C if o['total'] >= 800)),
                     waiting=sum(o['payment_method'] == 'waiting' for o in C), manual=sum(src(o['source']) == 'manual' for o in C),
                     by_family=Counter(fam(o) for o in C).most_common())
# customers
cust = Counter(o['cust'] for o in Q)
res['customers'] = dict(unique=len(cust), repeat_in_month=sum(1 for c, k in cust.items() if k > 1),
                        new_account_share=round(sum(1 for o in Q if o['cust_created'] and o['cust_created'][:10] >= o['created_at'][:10])/len(Q), 3))
cities = defaultdict(list)
for o in Q: cities[o['cust_city'] or '—'].append(o)
res['cities'] = {k: S(v) for k, v in sorted(cities.items(), key=lambda kv: -len(kv[1]))[:8]}
hours = defaultdict(list)
for o in Q: hours[int(o['created_at'][11:13])//4*4].append(o)
res['hours'] = {f'{k:02d}-{k+3:02d}': S(v) for k, v in sorted(hours.items())}
wd = defaultdict(list)
import datetime as dt
for o in Q: wd[dt.date.fromisoformat(o['created_at'][:10]).strftime('%a')].append(o)
res['weekday'] = {k: S(v) for k, v in wd.items()}
# decomposition start-of-month vs Dec 8-14 (centered)
def seg(days, key):
    r = defaultdict(lambda: [0, 0.0])
    for o in Q:
        if o['created_at'][:10] in days: k = key(o); r[k][0] += 1; r[k][1] += o['total']
    return r
res['decomp'] = {}
for name, key in (('band', lambda o: band(o['total'])), ('channel', lambda o: src(o['source'])), ('family', fam)):
    a, b = seg(P['p_start_1_2'], key), seg(P['p_8_14'], key); ks = sorted(set(a) | set(b))
    rows, A0, A1, M, V = decompose([(k, a[k][0], a[k][1], b[k][0], b[k][1]) for k in ks])
    res['decomp'][name] = {'aov0': round(A0, 1), 'aov1': round(A1, 1),
                           'rows': [[r[0], r[2], r[5], r[3], r[6], round((r[5]-r[2])*((r[3]+r[6])/2-A0) + r[8], 1)] for r in rows]}
json.dump(res, open(os.path.join(root, 'output', '50_month_dec.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: res[k] for k in ('all_orders', 'qualified', 'periods', 'bands', 'channels', 'cancel', 'customers')}, ensure_ascii=False))
for d, s in res['daily'].items(): print(d, s.get('n'), s.get('aov'), s.get('all'))
