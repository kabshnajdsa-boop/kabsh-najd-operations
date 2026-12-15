#!/usr/bin/env python3
"""Charts and scenario for the December AOV plan (brand chart style). Writes plan_dec/*.png and plan_dec/scenario.json"""
import json, os, sys
SK='/root/.claude/plugins/synced/bddad6b8-57a8-4a33-b2d4-c7543fd41f40_9b53876d-1ea0-468c-8fca-673f1c8dca7e/kabsh-najd-report/skills/kabsh-najd-report/scripts'
sys.path.insert(0, SK)
from chart_style import setup, COLORS
A = lambda s: s  # this matplotlib shapes Arabic natively; template A() double-reverses
plt = setup()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.join(root, 'plan_dec')
R = json.load(open(os.path.join(root, 'output', '50_month_dec.json')))
# 1 daily AOV
d = R['daily']; days = list(d); v = [d[k]['aov'] for k in days]
fig, ax = plt.subplots(figsize=(11, 4.6))
cols = [COLORS['red'] if x < 760 else COLORS['gold'] for x in v]
ax.bar([k[-2:] for k in days], v, color=cols)
ax.axhline(800, color=COLORS['graphite'], ls='--', lw=1.2); ax.text(-0.4, 805, A('الهدف 800'), fontsize=10, color=COLORS['graphite'])
for i, x in enumerate(v): ax.text(i, x + 6, f'{x:.0f}', ha='center', fontsize=9)
ax.set_ylim(600, 830); ax.set_title(A('متوسط الطلب يوميًا — 1 إلى 14 ديسمبر (ريال)')); ax.set_xlabel(A('اليوم'))
fig.tight_layout(); fig.savefig(os.path.join(out, 'c1_daily.png'), dpi=200); plt.close(fig)
# 2 value bands
b = R['bands']; labs = {'a <500': 'أقل من 500', 'b 500-699': '500–699', 'c 700-799': '700–799', 'd 800-999': '800–999', 'e 1000+': '1000 فأكثر'}
n = sum(x[0] for x in b.values())
fig, ax = plt.subplots(figsize=(11, 4.2))
ks = list(b); shares = [b[k][0]/n*100 for k in ks]
ax.bar([A(labs[k]) for k in ks], shares, color=[COLORS['red'], COLORS['olive'], COLORS['saffron'], COLORS['gold'], COLORS['graphite']])
for i, s in enumerate(shares): ax.text(i, s + 0.6, f'{s:.0f}%', ha='center', fontsize=10)
ax.set_title(A('توزيع الطلبات حسب قيمتها — 1 إلى 14 ديسمبر')); ax.set_ylabel(A('% من الطلبات'))
fig.tight_layout(); fig.savefig(os.path.join(out, 'c2_bands.png'), dpi=200); plt.close(fig)
# 3 channels
c = R['channels']; CN = {'api': 'قناة API', 'website': 'الموقع', 'app': 'التطبيق', 'manual': 'الطلبات اليدوية'}
ks = ['api', 'website', 'app', 'manual']
fig, ax1 = plt.subplots(figsize=(11, 4.4))
ax1.bar([A(CN[k]) for k in ks], [c[k]['aov'] for k in ks], color=COLORS['red'], width=0.5)
for i, k in enumerate(ks): ax1.text(i, c[k]['aov'] + 8, f"{c[k]['aov']:.0f}", ha='center', fontsize=10)
ax1.set_ylim(500, 850); ax1.set_ylabel(A('متوسط الطلب'))
ax2 = ax1.twinx(); ax2.plot([A(CN[k]) for k in ks], [c[k]['with_addon']*100 for k in ks], color=COLORS['gold'], marker='o', lw=2.5)
for i, k in enumerate(ks): ax2.text(i, c[k]['with_addon']*100 + 1.5, f"{c[k]['with_addon']*100:.0f}%", ha='center', fontsize=9, color=COLORS['olive'])
ax2.set_ylim(0, 40); ax2.set_ylabel(A('% طلبات فيها إضافة'))
ax1.set_title(A('متوسط الطلب ونسبة الإضافات حسب القناة'))
fig.tight_layout(); fig.savefig(os.path.join(out, 'c3_channels.png'), dpi=200); plt.close(fig)
# scenario (base = Dec 1-14 qualified orders, from order data)
S0 = R['qualified']['sales']; N0 = R['qualified']['n']; base = S0/N0
fam = R['families']; ch = R['channels']
steps = []
def add(label, dS=0.0, dN=0.0):
    global S0, N0
    S0 += dS; N0 += dN; steps.append((label, round(S0/N0, 1)))
N = R['qualified']['n']
add('استرجاع نصف الطلبات الكبيرة الملغاة (رابط دفع/عربون)', 0.5*R['cancel']['big_value'], 0.5*R['cancel']['big_n'])
add('«بوكسين» والسلات الكبيرة في الواجهة (4% من الطلبات من أقل من 500 إلى بوكسين)', 0.04*N*(927-385))
add('رفع نسبة الطلبات التي فيها إضافة من 20% إلى 30% (+150 ريال)', 0.10*N*150)
add('ترقية الحجم: 30% من بوكسات 5/8/14 و25% من «الجوهر»', 0.30*fam['box_5_8_14']['n']*170 + 0.25*fam['jawhar']['n']*150)
add('هدية فوق 850: 40% من شريحة 700–799 و10% من 500–699', 0.40*R['bands']['c 700-799'][0]*100 + 0.10*R['bands']['b 500-699'][0]*230)
add('نص بيع للطلبات اليدوية (نصف الفجوة مع الموقع)', 0.5*ch['manual']['n']*(ch['website']['aov']-ch['manual']['aov']))
likely = steps[-1][1]; overlap = round(base + (likely-base)*0.75, 1); cons = round(base + (likely-base)*0.4, 1)
json.dump({'base': round(base, 1), 'steps': steps, 'likely_no_overlap': likely, 'likely_after_overlap_25pct': overlap, 'conservative_40pct': cons}, open(os.path.join(out, 'scenario.json'), 'w'), ensure_ascii=False, indent=1)
# 4 bridge chart
labels = ['الوضع الحالي'] + [f'{i+1}' for i in range(len(steps))]
vals = [base] + [s[1] for s in steps]
fig, ax = plt.subplots(figsize=(11, 4.6))
prev = base
ax.bar(0, base-600, bottom=600, color=COLORS['graphite'])
ax.text(0, base + 4, f'{base:.0f}', ha='center', fontsize=10)
for i, (lab, val) in enumerate(steps, start=1):
    ax.bar(i, val-prev, bottom=prev, color=COLORS['red']); ax.text(i, val + 4, f'+{val-prev:.0f}', ha='center', fontsize=10); prev = val
ax.bar(len(steps)+1, overlap-600, bottom=600, color=COLORS['gold']); ax.text(len(steps)+1, overlap + 4, f'{overlap:.0f}', ha='center', fontsize=10, fontweight='bold')
ax.axhline(800, color=COLORS['graphite'], ls='--', lw=1.2); ax.text(-0.4, 806, A('الهدف 800'), fontsize=10)
ax.set_xticks(range(len(steps)+2)); ax.set_xticklabels([A('الحالي')] + [A(f'إجراء {i}') for i in range(1, len(steps)+1)] + [A('بعد التداخل')], fontsize=9)
ax.set_ylim(600, 840); ax.set_title(A('الطريق إلى 800: أثر كل إجراء على متوسط الطلب (ريال)'))
fig.tight_layout(); fig.savefig(os.path.join(out, 'c4_bridge.png'), dpi=200); plt.close(fig)
print(json.dumps(json.load(open(os.path.join(out, 'scenario.json'))), ensure_ascii=False, indent=1))
