"""Kabsh Najd 1-8 Dec 2025 (Salla reports + owner ad screenshots; NOT Joud engine). Same Kabsh layout, estimate flags."""
import json, base64, datetime, os
src = open("/home/user/kabsh-najd-operations/reports/render_pnl_images.py").read().split("def build(co):")[0]
exec(src)
Y = SCR + "y25/"; S = json.load(open(Y + "sales_kabsh.json")); A = json.load(open(Y + "ads_kabsh.json"))
t = dict(name="كبش نجد", logo="/tmp/hlb/kabsh_logo.png", bg="#F3E6CF", head="#9B1C20", headtxt="#F4E3C0", hl="#E8CFA0", hltxt="#3A0E10", final="#9B1C20", finaltxt="#F4E3C0",
         pos="#14532d", neg="#9B1C20", alt="#FBF5E8", alt2="#F3E8D2", title="#9B1C20", sub="#3A0E10", total="#9B1C20", totaltxt="#F4E3C0")
WA_DAY, OP_DAY, COST = 500.0, 14576.0, 0.71
SC={"2025-12-01":356,"2025-12-02":291,"2025-12-03":235,"2025-12-04":176,"2025-12-05":165,"2025-12-06":178,"2025-12-07":190,"2025-12-08":175}  # sales_count (orders counted in sales)
rows = []; T = dict(orders=0, gross=0, tax=0, disc=0, net=0, cogs=0, fee=0, ship=0, wa=0, op=0)
for d, (o, g, disc, tax, ship, fee) in S["days"].items():
    o = SC[d]; net = g - tax; cogs = net * COST; pre = net - cogs - fee - ship - WA_DAY - OP_DAY
    rows.append((d, o, net, pre))
    for k, v in zip(("orders", "gross", "tax", "disc", "net", "cogs", "fee", "ship", "wa", "op"), (o, g, tax, disc, net, cogs, fee, ship, WA_DAY, OP_DAY)): T[k] += v
adk = {"google_ads": "إعلانات جوجل", "meta": "إعلانات ميتا", "snap": "إعلانات سناب", "tiktok": "إعلانات تيك توك"}
ads = {k: A[k] for k in adk}; adt = sum(ads.values()); pre = T["net"] - T["cogs"] - T["fee"] - T["ship"] - T["wa"] - T["op"]; res = pre - adt
L = [("إجمالي المبيعات (سلة)", "شامل الضريبة والشحن", T["gross"], ""), ("ضريبة القيمة المضافة", "من تقرير سلة", -T["tax"], ""),
     ("صافي الإيرادات الإدارية (تقديري)", "المبيعات − الضريبة (الخصومات محتسبة داخل المبيعات)", T["net"], "hl"),
     ("المنتج والتغليف والهدر", "71% من صافي الإيراد (السياسة المعتمدة)", -T["cogs"], ""),
     ("رسوم الدفع الإلكتروني", "من سلة (قد لا تشمل عمولات تابي/تمارا)", -T["fee"], ""),
     ("مصاريف الشحن", "تكلفة الشحن المسجلة في سلة", -T["ship"], ""),
     ("رسائل واتساب", "تقدير: 500 ريال يوميًا × 8", -T["wa"], ""), ("مصاريف التشغيل (تقدير معتمد)", "14,576 × 8 أيام", -T["op"], ""),
     ("الربح قبل الإعلانات", "بعد المنتج والرسوم والشحن والواتساب والتشغيل", pre, "hl")]
for k, lab in adk.items(): L.append((lab, "من لقطات المالك — " + {"google_ads": "1–8 ديسمبر 2025", "meta": "حسابان: 1,540.47$ × 3.75 + 2,562.52 ريال", "snap": "6,153.76$ × 3.75", "tiktok": "1–8 ديسمبر 2025"}[k], -ads[k], ""))
L.append(("إجمالي الإعلانات", "جوجل + ميتا + سناب + تيك توك", -adt, "hl")); L.append(("الربح الإداري التقديري", "إجمالي 8 أيام (1–8 ديسمبر 2025)", res, "fin"))
cls = lambda v: "neg" if v < -0.004 else ""
def tr(l, d, v, k): return f'<tr class="{k}"><td>{l}</td><td>{d}</td><td class="{"" if k=="fin" else cls(v)}">{fmt(v)}</td></tr>'
items = "".join(tr(*x) for x in L)
dr = "".join(f'<tr><td>{int(d[-2:])} ديسمبر</td><td>{o}</td><td>{fmt(n)}</td><td class="{cls(p) or "pos"}">{fmt(p)}</td></tr>' for d, o, n, p in rows)
dr += f'<tr class="tot"><td>الإجمالي</td><td>{T["orders"]}</td><td>{fmt(T["net"])}</td><td>{fmt(pre)}</td></tr>'
now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3); stamp = f"الاستخراج: {now.day} ديسمبر {now.year} | {now:%H:%M} بتوقيت السعودية"
logo = "data:image/png;base64," + base64.b64encode(open(t["logo"], "rb").read()).decode()
notes = ["الفترة: 1–8 ديسمبر 2025 (للمقارنة بنفس الفترة من 2026). لم يكن الراقي وحلالنا يعملان حينها، فالتقرير لكبش نجد وحده.",
 "مصدر المبيعات: تقارير سلة (1,766 طلبًا)، وليس محرك جود (لا توجد تقارير جود قبل نوفمبر 2026)؛ فالأرقام تقديرية وأقل دقة من تقارير 2026.",
 "الإعلانات من لقطات المنصات التي أرسلها المالك (الدولار × 3.75) وهي مجمّعة للفترة ولا تُوزَّع على الأيام. رسوم الدفع الإلكتروني من سلة وقد لا تشمل عمولات التقسيط، فالربح قد يكون أعلى من الواقع.",
 "واتساب 500 ريال يوميًا تقدير من المالك، والتشغيل 14,576 يوميًا كما في 2026. لم تُخصم رسوم الدفع عند الاستلام (51 ريال) ولا محفظة أو مخصص COD.",
 "تقرير إداري تقديري وليس إقفالًا محاسبيًا."]
nh = "".join(f"<p>{n}</p>" for n in notes)
head = lambda a, b: f'<div class="hd"><div><h1>{a}</h1><h2>{b}</h2><p>{stamp}</p></div><img src="{logo}"></div>'
main = f'<html><head><meta charset="utf-8"><style>{css(t)}</style></head><body>{head("تقرير الربح والخسارة المجمّع","كبش نجد — 1–8 ديسمبر 2025")}<table class="items"><tr><th style="text-align:right">البند</th><th>تفاصيل الاحتساب</th><th style="text-align:left">المبلغ بالريال</th></tr>{items}</table><h3>نتيجة كل يوم (قبل الإعلانات)</h3><table class="day"><tr><th>اليوم</th><th>الطلبات</th><th>صافي الإيراد</th><th>الربح قبل الإعلانات</th></tr>{dr}</table><div class="notes">{nh}</div></body></html>'
keep = ("إجمالي المبيعات (سلة)", "صافي الإيرادات الإدارية (تقديري)", "المنتج والتغليف والهدر", "رسوم الدفع الإلكتروني", "مصاريف الشحن", "رسائل واتساب", "مصاريف التشغيل (تقدير معتمد)", "الربح قبل الإعلانات", "إجمالي الإعلانات", "الربح الإداري التقديري")
sm = f'<html><head><meta charset="utf-8"><style>{css(t)}</style></head><body>{head("ملخص الربح والخسارة المجمّع","كبش نجد — 1–8 ديسمبر 2025")}<div class="big"><div class="l">الربح الإداري التقديري</div><div class="v" style="direction:ltr">{fmt(res)}</div><div style="font-size:15px;margin-top:8px">قبل الإعلانات: {fmt(pre)}</div></div><div class="cnt">{T["orders"]} طلبًا | 8 أيام</div><table class="items">{"".join(tr(*x) for x in L if x[0] in keep)}</table><div class="notes">{nh}</div></body></html>'
os.makedirs("/tmp/pnl_html", exist_ok=True); open("/tmp/pnl_html/period_kabsh25.html", "w").write(main); open("/tmp/pnl_html/period_kabsh25_summary.html", "w").write(sm)
print({k: round(v, 2) for k, v in T.items()}, "pre", round(pre, 2), "ads", round(adt, 2), "res", round(res, 2))
