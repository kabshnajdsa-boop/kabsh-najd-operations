"""Full-month P&L for Hlalna (Nov 1-30, 2026), full + summary images in the approved layout.
Data (scratchpad): nov_hlalna_part1..3.json (Joud finance.pnl.daily days 1-26), day27..30_hlalna.json, ads_month_hlalna_nov.json
(joud-direct-marketing-v1 month reads; Snap may be unavailable), optional Meta WhatsApp figures.
Policy: missing values are NOT zero. If any ad platform is missing the headline is profit BEFORE ads and net is shown only as indicative.
usage: python3 render_pnl_hlalna_month.py  ->  /tmp/pnl_html/hlalna_month.html and hlalna_month_summary.html"""
import json, base64, datetime, os
src = open("/home/user/kabsh-najd-operations/reports/render_pnl_images.py").read().split("def build(co):")[0]
exec(src)
CO = "hlalna"; t = THEMES[CO]
DAYS = [f"2026-11-{i:02d}" for i in range(1, 31)]
raw = {}
for p in (1, 2, 3):
    raw.update(json.load(open(SCR + f"nov_hlalna_part{p}.json")))
for d in range(27, 31):
    raw[f"2026-11-{d:02d}"] = json.load(open(SCR + f"day{d}_hlalna.json"))
ADS = json.load(open(SCR + "ads_month_hlalna_nov.json"))
WA_DELIVERED_1_20 = 18600          # Meta WhatsApp Manager (owner-supplied, approx, 1-20 Nov)
WA_COST_1_20 = WA_DELIVERED_1_20 * 0.25
PLAT = [("google_ads", "إعلانات جوجل"), ("meta", "إعلانات ميتا"), ("snap", "إعلانات سناب"), ("tiktok", "إعلانات تيك توك")]

def day_ads(d):
    out = {}
    for k, _ in PLAT:
        pd = (ADS.get(k) or {}).get("per_day_sar")
        out[k] = pd.get(d) if pd else None
    return out

T = dict(orders=0, products=0, disc=0, shipc=0, shipd=0, wallet=0, cod=0, net=0, cogs=0, inst=0, tabby=0, tamara=0, deliv=0,
         adsum={k: 0 for k, _ in PLAT}, nodata=[], partial=[])
rows = []
for d in DAYS:
    v = raw.get(d, {})
    if not v.get("pnl"):
        T["nodata"].append(d); rows.append((d, None)); continue
    p = v["pnl"]; a = v["amounts"]; pm = v.get("payment_methods") or {}
    x = dict(orders=v["summary"].get("الطلبات المؤهلة") or 0, products=f(a["products before discount tax"]), disc=f(a["discounts before tax"]),
             shipc=f(a["shipping collected before tax"]), shipd=f(a["shipping discount before tax"]), wallet=f(a["wallet before tax"]), cod=f(a["cod reserve"]),
             net=f(a["net revenue"]), cogs=p["تكلفة البضاعة"], inst=p["رسوم التقسيط"] or 0,
             tabby=pm.get("tabby_installment", {}).get("installment_fees_sum", 0), tamara=pm.get("tamara_installment", {}).get("installment_fees_sum", 0), deliv=p["الشحن"] or 0)
    for k in x: T[k] += x[k]
    ad = day_ads(d); adk = sum(val for val in ad.values() if val is not None)
    for k, _ in PLAT:
        if ad[k] is not None: T["adsum"][k] += ad[k]
    pre = x["net"] - x["cogs"] - x["inst"] - x["deliv"]
    rows.append((d, dict(orders=x["orders"], net=x["net"], pre=pre, ads=adk, res=pre - adk)))
    if v.get("state") != "complete": T["partial"].append(d)
N = len(DAYS) - len(T["nodata"])
T["pre"] = T["net"] - T["cogs"] - T["inst"] - T["deliv"]
snap_missing = ADS["snap"].get("total_sar") is None
T["ads3"] = sum(T["adsum"][k] for k, _ in PLAT if k != "snap")
T["indic"] = T["pre"] - T["ads3"] - WA_COST_1_20

now = datetime.datetime.utcnow() + datetime.timedelta(hours=3)
stamp = f"الاستخراج: {now.day} ديسمبر {now.year} | {now:%H:%M} بتوقيت السعودية"
logo = "data:image/png;base64," + base64.b64encode(open(t["logo"], "rb").read()).decode()
cls = lambda v: "neg" if v < 0 else ""
diff = T["net"] - (T["products"] - T["disc"] + T["shipc"] - T["shipd"] - T["wallet"] - T["cod"])
oth = T["inst"] - T["tabby"] - T["tamara"]
L = [("مبيعات المنتجات", "قبل الخصومات والضريبة", T["products"], ""),
     ("الكوبونات والعروض", "خصومات قبل الضريبة", -T["disc"], ""),
     ("الشحن المحصل", "رسوم الشحن قبل الضريبة (بعد خصم الشحن)", T["shipc"] - T["shipd"], ""),
     ("المحفظة", "خصم إداري وفق نموذج جود", -T["wallet"], ""),
     ("مخصص الدفع عند الاستلام", "تقدير وفق النموذج الإداري", -T["cod"], ""),
     ("فروقات مطابقة الإيراد", "فرق بين نموذج جود والبنود أعلاه", diff, ""),
     ("صافي الإيرادات الإدارية", "مجموع الأيام المحتسبة", T["net"], "hl"),
     ("المنتج والتغليف والهدر", "71% من أساس المنتج وفق نموذج جود", -T["cogs"], ""),
     ("عمولة تابي", "وفق النموذج المعتمد", -T["tabby"], ""),
     ("عمولة تمارا", "وفق النموذج المعتمد", -T["tamara"], "")]
if abs(oth) > 0.5: L.append(("عمولات تقسيط أخرى", "وفق النموذج المعتمد", -oth, ""))
L += [("إجمالي عمولات التقسيط", "توضيحي: لا يخصم مرة ثانية", -T["inst"], "hl"),
      ("مصاريف التوصيل", "وفق سياسة جود (25 ريال للطلب المؤهل)", -T["deliv"], ""),
      ("الربح قبل الإعلانات والواتساب", "بعد المنتج والتقسيط والتوصيل", T["pre"], "hl")]
for k, lab in PLAT:
    if k == "snap" and snap_missing:
        L.append((lab, "غير متاح — فشل قراءة حساب سناب (يلزم رقم من المالك)", None, ""))
    else:
        L.append((lab, "جود: قراءة المنصة المباشرة" + (" (دولار × 3.75)" if k == "meta" else ""), -T["adsum"][k], ""))
L.append(("إجمالي الإعلانات المتاحة (بدون سناب)" if snap_missing else "إجمالي الإعلانات", "توضيحي: جوجل + ميتا + تيك توك", -T["ads3"], "hl"))
L.append(("رسائل حملات واتساب", f"ميتا: {WA_DELIVERED_1_20:,} واصلة (تقريبًا) × 0.25 — لـ1–20 نوفمبر فقط؛ 21–30 غير متاح", -WA_COST_1_20, ""))
L.append(("الربح بعد الإعلانات المتاحة (تقريبي)", "بدون سناب وبدون واتساب 21–30 — ليس نهائيًا", T["indic"], "fin"))

def tr(l, d, v, k):
    if v is None:
        return f'<tr class="{k}"><td>{l}</td><td>{d}</td><td class="neg">غير متاح</td></tr>'
    c = "" if k == "fin" else cls(v) if v < 0 else "pos" if l in ("مبيعات المنتجات", "الشحن المحصل") else ""
    return f'<tr class="{k}"><td>{l}</td><td>{d}</td><td class="{c}">{fmt(v)}</td></tr>'
items = "".join(tr(*x) for x in L)
drows = ""
for d, r in rows:
    dl = f"{int(d[-2:])} نوفمبر"
    if r is None:
        drows += f'<tr style="color:#999"><td>{dl}</td><td colspan="4">غير متاح — تعذر جلب التقرير من جود</td></tr>'; continue
    drows += f'<tr><td>{dl}</td><td>{r["orders"]}</td><td>{fmt(r["net"])}</td><td class="{cls(r["pre"]) or "pos"}">{fmt(r["pre"])}</td><td>{fmt(r["ads"])}*</td></tr>'
drows += f'<tr class="tot"><td>الإجمالي</td><td>{T["orders"]}</td><td>{fmt(T["net"])}</td><td>{fmt(T["pre"])}</td><td>{fmt(T["ads3"])}*</td></tr>'
good = sum(1 for d, r in rows if r and r["pre"] > 0)
best = max((x for x in rows if x[1]), key=lambda x: x[1]["pre"]); worst = min((x for x in rows if x[1]), key=lambda x: x[1]["pre"])
nod = "، ".join(str(int(x[-2:])) for x in T["nodata"])
partial = "، ".join(str(int(x[-2:])) for x in T["partial"])
notes = [f"الفترة: 1–30 نوفمبر 2026 بتوقيت الرياض. المصدر: تقارير جود اليومية (finance.pnl.daily) لحلالنا — {N} يومًا محتسبًا ({T['orders']} طلبًا مؤهلاً).",
         (f"أيام بلا بيانات في جود: {nod} — غير محتسبة (مبيعاتها وإعلاناتها) ولا تُعدّ أصفارًا." if nod else ""),
         ("إنفاق سناب غير متاح (فشل قراءة الحساب من المنصة مباشرة) فلا يمكن احتساب الربح النهائي؛ الربح المعتمد للعرض هو قبل الإعلانات. " if snap_missing else "") + "إنفاق جوجل وميتا وتيك توك من اتصال جود المباشر بالمنصات (joud-direct-marketing-v1)، الدولار × 3.75.",
         "* عمود الإعلانات في الجدول اليومي = جوجل + ميتا + تيك توك فقط (بدون سناب).",
         f"واتساب: رسائل 1–20 نوفمبر من إحصاءات ميتا ({WA_DELIVERED_1_20:,} واصلة تقريبًا × 0.25)؛ 21–30 نوفمبر غير متاح في جود (لا تكامل واتساب فعّال لحلالنا).",
         (f"أيام بحالة جزئية في جود ({partial}): بعض مصادر الإعلانات غير مكتملة في تقرير جود نفسه، لا تؤثر على المبيعات والتكلفة." if partial else ""),
         "لا تشمل مصاريف التشغيل (غير مطبقة على حلالنا).",
         f"أيام بربح قبل الإعلانات: {good} من {N}. أفضل يوم: {int(best[0][-2:])} نوفمبر ({fmt(best[1]['pre'])}) وأضعف يوم: {int(worst[0][-2:])} نوفمبر ({fmt(worst[1]['pre'])}).",
         "تقرير إداري تقديري وليس إقفالًا محاسبيًا."]
nh = "".join(f"<p>{n}</p>" for n in notes if n)
head = lambda title, sub: f'<div class="hd"><div><h1>{title}</h1><h2>{sub}</h2><p>{stamp}</p></div><img src="{logo}"></div>'
big_l = "الربح قبل الإعلانات" if snap_missing else "الربح الإداري التقديري"
big_v = T["pre"] if snap_missing else T["indic"]
sub_line = (f"بعد الإعلانات المتاحة (بدون سناب): {fmt(T['indic'])} — تقريبي" if snap_missing else "")
main = (f'<html><head><meta charset="utf-8"><style>{css(t)}</style></head><body>{head("تقرير الربح والخسارة الشهري", "نوفمبر 2026: من 1 إلى 30 نوفمبر — حلالنا")}'
        f'<table class="items"><tr><th style="text-align:right">البند</th><th>تفاصيل الاحتساب</th><th style="text-align:left">المبلغ بالريال</th></tr>{items}</table>'
        f'<h3>نتيجة كل يوم</h3><table class="day"><tr><th>اليوم</th><th>الطلبات</th><th>صافي الإيراد</th><th>الربح قبل الإعلانات</th><th>الإعلانات*</th></tr>{drows}</table><div class="notes">{nh}</div></body></html>')
keep = ("مبيعات المنتجات", "صافي الإيرادات الإدارية", "المنتج والتغليف والهدر", "إجمالي عمولات التقسيط", "مصاريف التوصيل", "الربح قبل الإعلانات والواتساب",
        "إجمالي الإعلانات المتاحة (بدون سناب)", "إجمالي الإعلانات", "إعلانات سناب", "رسائل حملات واتساب", "الربح بعد الإعلانات المتاحة (تقريبي)")
sitems = "".join(tr(*x) for x in L if x[0] in keep)
sm = (f'<html><head><meta charset="utf-8"><style>{css(t)}</style></head><body>{head("ملخص الربح والخسارة", "حلالنا — نوفمبر 2026 (1-30 نوفمبر)")}'
      f'<div class="big"><div class="l">{big_l}</div><div class="v" style="direction:ltr">{fmt(big_v)}</div><div style="font-size:15px;margin-top:8px">{sub_line}</div></div>'
      f'<div class="cnt">{T["orders"]} طلبًا مؤهلاً | {N} يومًا محتسبًا من 30</div><table class="items">{sitems}</table><div class="notes">{nh}</div></body></html>')
os.makedirs("/tmp/pnl_html", exist_ok=True)
open("/tmp/pnl_html/hlalna_month.html", "w").write(main); open("/tmp/pnl_html/hlalna_month_summary.html", "w").write(sm)
print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k in ("orders", "net", "cogs", "inst", "deliv", "pre", "ads3", "indic", "nodata", "partial", "adsum")}, N)
