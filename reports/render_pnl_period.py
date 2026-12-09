"""Per-store period P&L (aggregated daily Joud reports) -> full + summary HTML, brand theme per store.
usage: python3 render_pnl_period.py <co> <YYYY-MM-DD> <YYYY-MM-DD>   (co: kabsh|alraqi|hlalna)
Reads scratchpad day<YYYYMMDD>_<co>.json, adsover_<co>_<YYYYMMDD>.json, waover_kabsh_<YYYYMMDD>.json.
Policy (CLAUDE.md): Kabsh/Hlalna cost 71% (Joud model); Alraqi 80% of net revenue; operating 14,576/day Kabsh only;
WhatsApp 0.25/delivered; all 4 ad platforms required for every day (else abort, nothing is zero)."""
import json, base64, datetime, os, sys
src = open("/home/user/kabsh-najd-operations/reports/render_pnl_images.py").read().split("def build(co):")[0]
exec(src)
CO, START, END = sys.argv[1], sys.argv[2], sys.argv[3]
THEMES["kabsh"] = dict(name="كبش نجد", logo="/tmp/hlb/kabsh_logo.png", bg="#F3E6CF", head="#9B1C20", headtxt="#F4E3C0", accent="#9B1C20", hl="#E8CFA0", hltxt="#3A0E10",
                       final="#9B1C20", finaltxt="#F4E3C0", pos="#14532d", neg="#9B1C20", alt="#FBF5E8", alt2="#F3E8D2", title="#9B1C20", sub="#3A0E10", total="#9B1C20", totaltxt="#F4E3C0")
t = THEMES[CO]; NAME = t["name"]
OP = {"kabsh": 14576.0, "alraqi": 0.0, "hlalna": 0.0}[CO]
d0 = datetime.date.fromisoformat(START); d1 = datetime.date.fromisoformat(END)
DAYS = [(d0 + datetime.timedelta(i)).isoformat() for i in range((d1 - d0).days + 1)]
MN = {11: "نوفمبر", 12: "ديسمبر"}
PLAT = [("google_ads", "إعلانات جوجل"), ("meta", "إعلانات ميتا"), ("snap", "إعلانات سناب"), ("tiktok", "إعلانات تيك توك")]
def _g(pm,k):
    x=pm.get(k); return x.get("installment_fees_sum",0) if isinstance(x,dict) else 0
T = dict(orders=0, products=0, disc=0, shipc=0, shipd=0, wallet=0, cod=0, net=0, cogs=0, inst=0, tabby=0, tamara=0, deliv=0, wa=0, op=0, wamsg=0,
         ads={k: 0 for k, _ in PLAT}, excl=0, src_orders=0, partial=[])
rows = []
for d in DAYS:
    tag = d.replace("-", ""); v = json.load(open(SCR + f"day{tag}_{CO}.json"))
    if not v.get("pnl"): sys.exit(f"STOP: no P&L for {d} {CO}")
    ov = json.load(open(SCR + f"adsover_{CO}_{tag}.json")); ov.pop("_source", None)
    if any(ov.get(k) is None for k, _ in PLAT): sys.exit(f"STOP: ads missing for {d} {CO}")
    p = v["pnl"]; a = v["amounts"]; pm = v.get("payment_methods") or {}
    net = f(a["net revenue"]); cogs = alraqi_cost(d, net, p["تكلفة البضاعة"]) if CO == "alraqi" else p["تكلفة البضاعة"]
    w = v.get("whatsapp") or {}
    if CO == "kabsh":
        wm = json.load(open(SCR + f"waover_kabsh_{tag}.json"))["delivered"]
    else:
        wm = w.get("delivered") or 0
    x = dict(orders=v["summary"].get("الطلبات المؤهلة") or 0, products=f(a["products before discount tax"]), disc=f(a["discounts before tax"]),
             shipc=f(a["shipping collected before tax"]), shipd=f(a["shipping discount before tax"]), wallet=f(a["wallet before tax"]), cod=f(a["cod reserve"]),
             net=net, cogs=cogs, inst=p["رسوم التقسيط"] or 0, tabby=_g(pm,"tabby_installment"),
             tamara=_g(pm,"tamara_installment"), deliv=p["الشحن"] or 0, wamsg=wm, wa=wm * WA_RATE, op=OP)
    for k in x: T[k] += x[k]
    ad = sum(ov[k] for k, _ in PLAT)
    for k, _ in PLAT: T["ads"][k] += ov[k]
    pre = x["net"] - x["cogs"] - x["inst"] - x["deliv"] - x["wa"] - x["op"]
    rows.append((d, dict(orders=x["orders"], net=x["net"], pre=pre, ads=ad, res=pre - ad)))
    gaps = {str(g).split(":")[-1] for g in (v.get("source_gaps") or []) if str(g).startswith(("order_items_missing", "invoice_not_yet_issued", "approved_product_cost_missing"))}
    T["excl"] += len(gaps); T["src_orders"] += v["summary"].get("source order count") or 0
    if v["state"] != "complete": T["partial"].append(d)
N = len(DAYS)
T["pre"] = T["net"] - T["cogs"] - T["inst"] - T["deliv"] - T["wa"] - T["op"]
T["adst"] = sum(T["ads"].values()); T["res"] = T["pre"] - T["adst"]
now = datetime.datetime.utcnow() + datetime.timedelta(hours=3)
stamp = f"الاستخراج: {now.day} ديسمبر {now.year} | {now:%H:%M} بتوقيت السعودية"
logo = "data:image/png;base64," + base64.b64encode(open(t["logo"], "rb").read()).decode()
cls = lambda v: "neg" if v < -0.004 else ""
diff = T["net"] - (T["products"] - T["disc"] + T["shipc"] - T["shipd"] - T["wallet"] - T["cod"])
oth = T["inst"] - T["tabby"] - T["tamara"]
cp = "80% من صافي الإيراد (بعد الخصم وقبل الضريبة) — سياسة الراقي" if CO == "alraqi" else "71% من أساس المنتج وفق نموذج جود"
L = [("مبيعات المنتجات", "قبل الخصومات والضريبة", T["products"], ""),
     ("الكوبونات والعروض", "خصومات قبل الضريبة", -T["disc"], ""),
     ("الشحن المحصل", "رسوم الشحن قبل الضريبة (بعد خصم الشحن)", T["shipc"] - T["shipd"], ""),
     ("المحفظة", "خصم إداري وفق نموذج جود", -T["wallet"], ""),
     ("مخصص الدفع عند الاستلام", "تقدير وفق النموذج الإداري", -T["cod"], ""),
     ("فروقات مطابقة الإيراد", "فرق بين نموذج جود والبنود أعلاه", diff, ""),
     ("صافي الإيرادات الإدارية", "مجموع الأيام", T["net"], "hl"),
     ("المنتج والتغليف والهدر", cp, -T["cogs"], ""),
     ("عمولة تابي", "وفق النموذج المعتمد", -T["tabby"], ""),
     ("عمولة تمارا", "وفق النموذج المعتمد", -T["tamara"], "")]
if abs(oth) > 0.5: L.append(("عمولات تقسيط أخرى", "وفق النموذج المعتمد", -oth, ""))
L.append(("مصاريف التوصيل", "وفق سياسة جود" + (" (الراقي: 25 ر.س لطلب غير مستلم > 800)" if CO == "alraqi" else " (25 ريال للطلب المؤهل)"), -T["deliv"], ""))
wa_d = (f"{T['wamsg']:,} رسالة واصلة × 0.25 (كرزون)" if CO == "kabsh" else f"{T['wamsg']:,} رسالة واصلة × 0.25" if T["wamsg"] else "لا رسائل واصلة مسجلة في جود")
L.append(("رسائل حملات واتساب", wa_d, -T["wa"], ""))
if OP: L.append(("مصاريف التشغيل (تقدير معتمد)", f"14,576 × {N} أيام", -T["op"], ""))
L.append(("الربح قبل الإعلانات", "بعد المنتج والتقسيط والتوصيل والواتساب" + (" والتشغيل" if OP else ""), T["pre"], "hl"))
for k, lab in PLAT:
    L.append((lab, "جود: قراءة المنصة المباشرة" + (" (دولار × 3.75)" if k == "meta" else ""), -T["ads"][k], ""))
L.append(("إجمالي الإعلانات", "جوجل + ميتا + سناب + تيك توك", -T["adst"], "hl"))
L.append(("الربح الإداري التقديري", f"إجمالي {N} أيام (1–{d1.day} {MN[d1.month]})", T["res"], "fin"))

def tr(l, d, v, k):
    c = "" if k == "fin" else cls(v) if v < 0 else "pos" if l in ("مبيعات المنتجات", "الشحن المحصل") else ""
    return f'<tr class="{k}"><td>{l}</td><td>{d}</td><td class="{c}">{fmt(v)}</td></tr>'
items = "".join(tr(*x) for x in L)
drows = ""
for d, r in rows:
    drows += f'<tr><td>{int(d[-2:])} {MN[int(d[5:7])]}</td><td>{r["orders"]}</td><td>{fmt(r["net"])}</td><td>{fmt(r["pre"])}</td><td>{fmt(r["ads"])}</td><td class="{cls(r["res"]) or "pos"}">{fmt(r["res"])}</td></tr>'
drows += f'<tr class="tot"><td>الإجمالي</td><td>{T["orders"]}</td><td>{fmt(T["net"])}</td><td>{fmt(T["pre"])}</td><td>{fmt(T["adst"])}</td><td>{fmt(T["res"])}</td></tr>'
good = sum(1 for d, r in rows if r["res"] > 0)
best = max(rows, key=lambda x: x[1]["res"]); worst = min(rows, key=lambda x: x[1]["res"])
dl = lambda d: f"{int(d[-2:])} {MN[int(d[5:7])]}"
notes = [f"الفترة: {dl(DAYS[0])} – {dl(DAYS[-1])} 2026 بتوقيت الرياض ({N} أيام). المصدر: تقارير جود اليومية (finance.pnl.daily) لـ{NAME} — {T['orders']} طلبًا مؤهلاً.",
         "إنفاق الإعلانات (جوجل وميتا وسناب وتيك توك) من اتصال جود المباشر بالمنصات (joud-direct-marketing-v1)، الدولار × 3.75، وهو مكتمل لكل الأيام.",
         ("واتساب: عدد الرسائل الواصلة من جدول كرزون المدمج في تقرير جود (واصلة + مقروءة) لأن تقرير الواتساب نفسه غير جاهز؛ ويومي السابع والثامن من ديسمبر بلا رسائل مسجلة." if CO == "kabsh" else
          "واتساب: لا تكامل رسائل فعّال لحلالنا في جود، فلا رسائل محتسبة." if CO == "hlalna" else "واتساب: الرسائل الواصلة كما في تقرير جود."),
         ("مصاريف التشغيل 14,576 يوميًا تقدير معتمد وتخص كبش نجد فقط." if CO == "kabsh" else f"لا تشمل مصاريف التشغيل (غير مطبقة على {NAME})."),
         (f"تنبيه: الإيراد والتكلفة أقل من الواقع — استُبعدت من تقارير جود {T['excl']} طلبًا (من {T['src_orders']} مصدرًا) لعدم صدور الفاتورة أو نقص تكلفة المنتج؛ وتقارير جود لأغلب الأيام بحالة جزئية، فستتغير الأرقام بعد اكتمال الفواتير." if CO == "alraqi" else ""),
         f"أيام بربح: {good} من {N}. أفضل يوم: {dl(best[0])} ({fmt(best[1]['res'])}) وأضعف يوم: {dl(worst[0])} ({fmt(worst[1]['res'])}).",
         "تقرير إداري تقديري وليس إقفالًا محاسبيًا."]
nh = "".join(f"<p>{n}</p>" for n in notes if n)
head = lambda title, sub: f'<div class="hd"><div><h1>{title}</h1><h2>{sub}</h2><p>{stamp}</p></div><img src="{logo}"></div>'
rng = f"1–{d1.day} {MN[d1.month]} 2026" if d0.day == 1 else f"{d0.day}–{d1.day} {MN[d1.month]} 2026"
main = (f'<html><head><meta charset="utf-8"><style>{css(t)}</style></head><body>{head("تقرير الربح والخسارة المجمّع", f"{NAME} — {rng}")}'
        f'<table class="items"><tr><th style="text-align:right">البند</th><th>تفاصيل الاحتساب</th><th style="text-align:left">المبلغ بالريال</th></tr>{items}</table>'
        f'<h3>نتيجة كل يوم</h3><table class="day"><tr><th>اليوم</th><th>الطلبات</th><th>صافي الإيراد</th><th>الربح قبل الإعلانات</th><th>الإعلانات</th><th>النتيجة</th></tr>{drows}</table><div class="notes">{nh}</div></body></html>')
keep = ("مبيعات المنتجات", "صافي الإيرادات الإدارية", "المنتج والتغليف والهدر", "مصاريف التوصيل", "رسائل حملات واتساب", "مصاريف التشغيل (تقدير معتمد)", "الربح قبل الإعلانات", "إجمالي الإعلانات", "الربح الإداري التقديري")
sitems = "".join(tr(*x) for x in L if x[0] in keep or x[0].startswith("عمولة") and False)
sitems = sitems.replace('</table>', '')
inst_row = tr("إجمالي عمولات التقسيط", "تابي + تمارا + أخرى", -T["inst"], "")
sitems = sitems.replace(tr("مصاريف التوصيل", L[[x[0] for x in L].index("مصاريف التوصيل")][1], -T["deliv"], ""), inst_row + tr("مصاريف التوصيل", L[[x[0] for x in L].index("مصاريف التوصيل")][1], -T["deliv"], ""))
sm = (f'<html><head><meta charset="utf-8"><style>{css(t)}</style></head><body>{head("ملخص الربح والخسارة المجمّع", f"{NAME} — {rng}")}'
      f'<div class="big"><div class="l">الربح الإداري التقديري</div><div class="v" style="direction:ltr">{fmt(T["res"])}</div><div style="font-size:15px;margin-top:8px">قبل الإعلانات: {fmt(T["pre"])}</div></div>'
      f'<div class="cnt">{T["orders"]} طلبًا مؤهلاً | {N} أيام محتسبة</div><table class="items">{sitems}</table><div class="notes">{nh}</div></body></html>')
os.makedirs("/tmp/pnl_html", exist_ok=True)
open(f"/tmp/pnl_html/period_{CO}.html", "w").write(main); open(f"/tmp/pnl_html/period_{CO}_summary.html", "w").write(sm)
print(CO, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k not in ("partial",)}, "partial:", T["partial"])
json.dump(dict(ok=True, state=("partial" if T["partial"] else "complete"), net=T["net"], cogs=T["cogs"], inst=T["inst"], deliv=T["deliv"], orders=T["orders"], wa=T["wa"], wa_note="", op=T["op"],
               ads=T["adst"], adsv=dict(T["ads"]), adsrc="joud", excl_orders=T["excl"], src_orders=T["src_orders"]), open(SCR + f"period_{CO}_{START}_{END}.json", "w"))
