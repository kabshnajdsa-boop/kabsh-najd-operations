"""Halalna AOV review Nov 1 – Dec 7 2026 (Asia/Riyadh). Run prep2.py first (inside data/)."""
import json, os, sys
import numpy as np, pandas as pd

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
df = pd.read_pickle(os.path.join(D, 'orders2.pkl'))
it = pd.read_csv(os.path.join(D, 'items2.csv'))
q = df[df.qualified].copy()
qi = it[it.order_id.isin(q.order_id)].merge(q[['order_id', 'total', 'period']], on='order_id')
N = len(q); BASE = q.total.mean(); TARGET = 850

def s(x):
    return dict(orders=len(x), sales=round(x.total.sum()), aov=round(x.total.mean(), 1), median=round(x.total.median(), 1),
                share_ge_850=round((x.total >= 850).mean(), 3), share_lt_800=round((x.total < 800).mean(), 3),
                lines=round(x.n_lines.mean(), 2), units=round(x.units.mean(), 2), single_line=round((x.n_lines == 1).mean(), 3))

out = {'base': s(q), 'by_period': {k: s(g) for k, g in q.groupby('period')}}
q['week'] = q.day.dt.to_period('W-SAT').astype(str)
out['by_week'] = {k: s(g) for k, g in q.groupby('week')}
bands = q.groupby('band', observed=True).agg(orders=('total', 'size'), avg=('total', 'mean'), sales=('total', 'sum'))
bands['share'] = bands.orders / N; bands['sales_share'] = bands.sales / bands.sales.sum()
out['bands'] = bands.round(3).reset_index().to_dict('records')
fam = q.groupby('primary_family').agg(orders=('total', 'size'), avg=('total', 'mean'), lt800=('total', lambda x: (x < 800).mean()))
out['families'] = fam.round(3).reset_index().to_dict('records')

lt = q[q.total < 800]
out['lt800'] = dict(orders=len(lt), share=round(len(lt) / N, 3), avg=round(lt.total.mean(), 1), avg_gap=round((TARGET - lt.total).mean(), 1),
                    sales_share=round(lt.total.sum() / q.total.sum(), 3))
lead = qi.sort_values('est_value', ascending=False).drop_duplicates('order_id')[['order_id', 'name']]
ld = lt.merge(lead, on='order_id').groupby('name').total.agg(['size', 'mean']).sort_values('size', ascending=False).head(15)
out['lt800_lead_products'] = ld.round(0).reset_index().to_dict('records')

isnb = qi.name.str.contains('بوكس') & qi.name.str.contains('نعيمي')
nb = q[q.order_id.isin(qi[isnb].order_id)]
other = qi[qi.order_id.isin(nb.order_id) & ~isnb]
out['naimi_box'] = dict(orders=len(nb), aov=round(nb.total.mean(), 1), single_line=round((nb.n_lines == 1).mean(), 3),
                        lt800=round((nb.total < 800).mean(), 3), attach_any=round(other.order_id.nunique() / len(nb), 3),
                        attach_hashi=round(other[other.species == 'حاشي'].order_id.nunique() / len(nb), 3),
                        attach_veal=round(other[other.species == 'عجل'].order_id.nunique() / len(nb), 3),
                        sizes=qi[isnb].name.value_counts().to_dict())
veal = qi[qi.species == 'عجل']
out['veal'] = dict(orders=int(veal.order_id.nunique()), share=round(veal.order_id.nunique() / N, 3), last_order=str(veal.day.max().date()) if 'day' in veal else None)
box = qi[qi.family == 'بوكسات']
out['box_qty2'] = box.groupby('period').qty.apply(lambda x: round((x >= 2).mean(), 3)).to_dict()
allnz = df[df.total > 0]
out['cancel_rate'] = round(allnz.status.eq('canceled').mean(), 3)
out['payment_aov'] = q.groupby('payment_method').total.mean().round(0).to_dict()

# simulation (shares from this window; adoption/uplift are stated assumptions)
segs = {
    'box_lt800': q[(q.total < 800) & (q.primary_family == 'بوكسات')],
    'cuts': q[(q.total < 800) & (q.primary_family == 'قطعيات ومفروم')],
    'kitchen_lt800': q[(q.total < 800) & (q.primary_family == 'مطبخ حلالنا')],
    'near_850': q[(q.total >= 650) & (q.total < 850)],
}
levers = [
    ('L1', 'ترقية البوكس + إضافة حاشي داخل السلة', 'box_lt800', (0.15, 0.30, 0.40), (300, 330, 350)),
    ('L2', 'سلة الأسبوع للقطعيات (حد أدنى 600) مع توصيل مجاني', 'cuts', (0.12, 0.25, 0.35), (250, 300, 330)),
    ('L3', 'صحن ثانٍ/ترقية لذبيحة كاملة في المطبخ', 'kitchen_lt800', (0.15, 0.30, 0.40), (200, 250, 300)),
    ('L4', 'توصيل مجاني من 850 مع شريط تقدّم', 'near_850', (0.20, 0.40, 0.55), (110, 130, 140)),
]
rows = []
for lid, name, seg, adopt, up in levers:
    sh = len(segs[seg]) / N
    rows.append(dict(id=lid, lever=name, segment_share=round(sh, 3), seg_avg=round(segs[seg].total.mean(), 1),
                     cons=round(sh * adopt[0] * up[0], 1), like=round(sh * adopt[1] * up[1], 1), stretch=round(sh * adopt[2] * up[2], 1),
                     adoption=adopt, uplift=up))
hi = q.total >= 1000; m_hi = q.total[hi].mean(); m_lo = q.total[q.total < 400].mean()
for k, pp in zip(['cons', 'like', 'stretch'], [0.02, 0.05, 0.09]):
    pass
mix = dict(id='L5', lever='توجيه الإعلانات والواجهة للبوكسات الكبيرة والذبائح (رفع حصة ≥1000)', segment_share=round(hi.mean(), 3), seg_avg=round(m_hi, 1),
           cons=round(0.02 * (m_hi - m_lo), 1), like=round(0.05 * (m_hi - m_lo), 1), stretch=round(0.09 * (m_hi - m_lo), 1),
           adoption='+2 / +5 / +9 نقاط', uplift=f'{m_hi:.0f}−{m_lo:.0f}')
rows.append(mix)
sim = pd.DataFrame(rows)
OVER = 0.9
scen = {k: dict(gross=round(sim[k].sum(), 1), net=round(sim[k].sum() * OVER, 1), aov=round(BASE + sim[k].sum() * OVER, 1)) for k in ['cons', 'like', 'stretch']}
out['simulation'] = dict(levers=sim.to_dict('records'), scenarios=scen, overlap_haircut=1 - OVER, needed=round(TARGET - BASE, 1))

# per-order sheet with suggested action
def suggest(r):
    g = TARGET - r.total
    if g <= 0: return 'فوق المستهدف'
    fam, sp = r.primary_family, str(r.species_set)
    if fam == 'بوكسات' and 'نعيمي' in sp and g <= 520: return 'إضافة حاشي صغير مشكل 10 كجم (499) أو مفروم حاشي 3 كجم (149) + ترقية الحجم'
    if fam == 'بوكسات' and g <= 330: return 'ترقية للحجم الأكبر (+300) أو حاشي مشكل 3 كجم (165)'
    if fam == 'بوكسات': return 'بوكس ثانٍ بخصم 5% أو ترقية إلى الكبير (999)'
    if fam == 'مطبخ حلالنا': return 'ترقية لذبيحة كاملة محمرة (869) أو طبق ثانٍ'
    if fam == 'قطعيات ومفروم': return 'سلة الأسبوع: قطعيات 1 كجم + مفروم 3 كجم حتى 600+'
    if fam == 'نصف خروف جذع': return 'إضافة مفروم/حاشي 3 كجم'
    return 'إضافة مكمّل'
q['suggested_action'] = q.apply(suggest, axis=1)
sheet = q[['ref', 'created', 'period', 'status', 'payment_method', 'channel' if 'channel' in q else 'source', 'city', 'cust', 'total', 'band', 'gap_to_850',
           'primary_family', 'species_set', 'n_lines', 'units', 'items_text', 'suggested_action']].sort_values('created')
sheet.to_csv(os.path.join(D, 'orders_per_order_review.csv'), index=False)
out['suggest_counts'] = q[q.total < 850].suggested_action.value_counts().to_dict()
json.dump(out, open(os.path.join(D, 'metrics.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)

xl = os.path.join(os.path.dirname(D), 'hlalna_orders_nov_dec_2026.xlsx')
with pd.ExcelWriter(xl, engine='openpyxl') as w:
    pd.DataFrame([{'المؤشر': k, 'القيمة': v} for k, v in s(q).items()]).to_excel(w, sheet_name='الخلاصة', index=False)
    pd.DataFrame(out['by_period']).T.reset_index(names='الفترة').to_excel(w, sheet_name='الفترات', index=False)
    pd.DataFrame(out['by_week']).T.reset_index(names='الأسبوع').to_excel(w, sheet_name='الأسابيع', index=False)
    bands.round(3).reset_index().to_excel(w, sheet_name='الشرائح', index=False)
    fam.round(3).reset_index().to_excel(w, sheet_name='الفئات', index=False)
    ld.round(0).reset_index().to_excel(w, sheet_name='أقل من 800', index=False)
    sim.to_excel(w, sheet_name='المحاكاة', index=False)
    sheet.to_excel(w, sheet_name='كل الطلبات', index=False)
print(json.dumps({k: out[k] for k in ['base', 'lt800', 'naimi_box', 'veal', 'box_qty2', 'cancel_rate']}, ensure_ascii=False))
print(json.dumps(out['simulation']['scenarios'], ensure_ascii=False)); print(sim[['id', 'segment_share', 'seg_avg', 'cons', 'like', 'stretch']])
print(out['suggest_counts'])
