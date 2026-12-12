"""Consolidated single-day P&L (3 stores) from Joud day JSONs. usage: python3 render_pnl_all_day.py 2026-11-29
Kabsh: 14,576 owner-estimate operating cost applied (as in the approved report), WhatsApp 0.19 per Joud pnl; Alraqi/Hlalna: no operating cost, WhatsApp delivered x 0.25.
Optional ad overrides: scratchpad/adsover_<co>_<DD>.json {google_ads, meta, snap, tiktok} (e.g. from platform dashboard screenshots)."""
import json, base64, datetime, os, sys
src=open("/home/user/kabsh-najd-operations/reports/render_pnl_images.py").read().split("import os\nos.makedirs")[0]
exec(src)
DAY=sys.argv[1] if len(sys.argv)>1 else "2026-11-29"; DN=int(DAY[-2:]); MON=int(DAY[5:7]); MN={11:"نوفمبر",12:"ديسمبر"}.get(MON,str(MON)); DAY_AR=f"{DN} {MN} {DAY[:4]}"; TAG=DAY.replace("-","") if MON!=11 else str(DN)
NAME={"kabsh":"كبش نجد","alraqi":"الراقي","hlalna":"حلالنا"}; WA_RATE={"kabsh":0.25,"alraqi":0.25,"hlalna":0.25}; OP={"kabsh":14576.0,"alraqi":0.0,"hlalna":0.0}
HEADC={"kabsh":("#9B1C20","#F4E3C0"),"alraqi":("#111111","#C5A04A"),"hlalna":("#5B2A12","#F6E9D3")}
LOGO={"kabsh":"/tmp/hlb/kabsh_logo.png","alraqi":"/tmp/hlb/arlogo.png","hlalna":"/tmp/hlb/og.png"}
def load(co):
    p=SCR+f"day{TAG}_{co}.json"
    if not os.path.exists(p): return None
    d=json.load(open(p))
    if not d.get("pnl"): return dict(ok=False,state=d.get("state"),notes=d.get("source_gaps"))
    pn=d["pnl"]; w=d.get("whatsapp") or {}
    wo=SCR+f"waover_{co}_{TAG}.json"
    if co=="kabsh" and os.path.exists(wo): wa=json.load(open(wo))["delivered"]*WA_RATE[co]; wa_note=f"{json.load(open(wo))['delivered']} رسالة واصلة × 0.25"
    elif co=="kabsh": wa=pn.get("واتساب") or 0; wa_note="تقدير جود (0.19 للرسالة) — غير مؤكد"
    else:
        dl=w.get("delivered"); wa=(dl*WA_RATE[co]) if dl is not None else None; wa_note=f"{dl} رسالة واصلة × 0.25" if dl is not None else "غير متاح"
    ov=SCR+f"adsover_{co}_{TAG}.json"; adsv=json.load(open(ov)) if os.path.exists(ov) else None
    adsrc=adsv.pop('_source',None) if adsv else None; ads=sum(adsv.values()) if adsv else None
    _net=f(d["amounts"]["net revenue"]); _cogs=alraqi_cost(DAY,_net,pn["تكلفة البضاعة"]) if co=="alraqi" else pn["تكلفة البضاعة"]
    r=dict(ok=True,state=d["state"],net=_net,cogs=_cogs,inst=pn["رسوم التقسيط"] or 0,deliv=pn["الشحن"] or 0,orders=d["summary"].get("الطلبات المؤهلة"),
        wa=wa,wa_note=wa_note,op=OP[co],ads=ads,adsv=adsv,adsrc=adsrc,excl_orders=((d.get('orders_excluded') or {}).get('source_minus_eligible') if any(str(g).startswith(('order_items_missing','invoice_not_yet_issued','invoice_missing')) for g in (d.get('source_gaps') or [])) and (d.get('orders_excluded') or {}).get('source_minus_eligible') is not None else len({str(g).split(':')[-1] for g in (d.get('source_gaps') or []) if str(g).startswith(('order_items_missing','invoice_not_yet_issued','approved_product_cost_missing'))})),src_orders=(d['summary'].get('source order count') if any(('order_items_missing' in str(g) or 'invoice_not_yet_issued' in str(g) or 'invoice_missing' in str(g)) for g in (d.get('source_gaps') or [])) else None),gaps=d.get("source_gaps") or [])
    if wa is None: r["ok_wa"]=False
    return r
D={co:load(co) for co in NAME}
def pre(r): return None if (r is None or not r["ok"] or r["wa"] is None) else r["net"]-r["cogs"]-r["inst"]-r["deliv"]-r["wa"]-r["op"]
def net(r): return None if (pre(r) is None or r["ads"] is None) else pre(r)-r["ads"]
cls=lambda v:"neg" if (v is not None and v<-0.004) else ""
def cell(v,fm=fmt,neg=False,integer=False): 
    if integer and v is not None: return f"<td>{int(v):,}</td>"
    if v is None: return '<td style="color:#999">غير متاح</td>'
    v=-v if neg else v; return f'<td class="{cls(v)}">{fm(v)}</td>'
def total(fn):
    vals=[fn(D[c]) for c in NAME if D[c] and D[c]["ok"]]; 
    return None if any(v is None for v in vals) or not vals else sum(vals)
def rows():
    R=[]
    def line(label,fn,neg=False,cl="",allow_partial=True,integer=False):
        cs="".join(cell(fn(D[c]) if (D[c] and D[c]["ok"]) else None,neg=neg,integer=integer) for c in NAME)
        vals=[fn(D[c]) for c in NAME if D[c] and D[c]["ok"]]
        known=[v for v in vals if v is not None]
        t=sum(known) if known else None
        tt=cell(t,neg=neg,integer=integer) if (len(known)==len(vals) and known) or (allow_partial and known) else cell(None)
        if allow_partial and known and (len(known)<len(vals) or len(vals)<len(NAME)): tt=tt.replace('</td>','*</td>')
        R.append(f'<tr class="{cl}"><td>{label}</td>{cs}{tt.replace("<td ","<td class=\'t \" ",1) if False else tt}</tr>')
    line("الطلبات المؤهلة",lambda r:r["orders"] if r else None,cl="",integer=True)
    line("صافي الإيرادات الإدارية",lambda r:r["net"],cl="hl")
    line("المنتج والتغليف والهدر",lambda r:r["cogs"],True)
    line("عمولات التقسيط",lambda r:r["inst"],True)
    line("رسائل واتساب",lambda r:r["wa"],True)
    line("مصاريف التشغيل (تقدير)",lambda r:r["op"],True)
    line("مصاريف التوصيل",lambda r:r["deliv"],True)
    line("الربح قبل الإعلانات",pre,cl="hl",allow_partial=False)
    line("الإعلانات (4 منصات)",lambda r:r["ads"],True,allow_partial=False)
    line("الربح الإداري التقديري",net,cl="fin",allow_partial=False)
    return "".join(R)
def fixorders(h): return h
head="".join(f'<th style="background:{HEADC[c][0]};color:{HEADC[c][1]}">{NAME[c]}</th>' for c in NAME)
tbl=f'<table class="m"><tr><th style="text-align:right;background:#1B1B1F;color:#C9A24B">البند</th>{head}<th style="background:#1B1B1F;color:#C9A24B">الإجمالي</th></tr>{rows()}</table>'
pre_t=total(pre); net_t=total(net)
avail=[c for c in NAME if D[c] and D[c]["ok"]]; miss=[NAME[c] for c in NAME if c not in avail]
t=dict(THEMES["alraqi"]); t.update(bg="#EFE9DD",head="#1B1B1F",headtxt="#C9A24B",title="#1B1B1F",sub="#333",alt="#FAF7F0",alt2="#F1EBDD",hl="#E3CF98",final="#1B1B1F",finaltxt="#C9A24B",total="#1B1B1F",totaltxt="#C9A24B",hltxt="#1B1B1F",pos="#14532d",neg="#B3261E")
extra=f""".hd img{{height:64px;margin-right:6px}}.m td{{padding:11px 10px;font-size:14px;text-align:center;direction:ltr}}.m td:first-child{{text-align:right;font-weight:700;direction:rtl}}
.m tr:nth-child(odd) td{{background:{t['alt']}}}.m tr:nth-child(even) td{{background:{t['alt2']}}}.m tr.hl td{{background:{t['hl']}!important}}.m tr.fin td{{background:#1B1B1F!important;color:#C9A24B!important;font-size:16px;font-weight:800}}
.m td.neg{{color:{t['neg']}}}.m tr.fin td.neg{{color:#ff9d93!important}}.m th{{font-size:14px;padding:11px 8px}}body{{width:760px}}"""
now=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3); stamp=f"الاستخراج: {now.day} {({11:"نوفمبر",12:"ديسمبر"}.get(now.month,now.month))} {now.year} | {now:%H:%M} بتوقيت السعودية"
logos="".join(f'<img src="data:image/png;base64,{base64.b64encode(open(LOGO[c],"rb").read()).decode()}">' for c in ("kabsh","alraqi","hlalna"))
if net_t is not None: bigl,bigv,sub="إجمالي الربح الإداري التقديري للشركة",net_t,f"بعد خصم الإعلانات — قبلها: {fmt(pre_t)}"
else:
    bigl="إجمالي الربح قبل الإعلانات"+(f" ({'، '.join(NAME[c] for c in avail)} فقط)" if miss else ""); bigv=pre_t
    wa_ads=[c for c in avail if D[c]["ads"] is not None]; no_ads=[NAME[c] for c in avail if D[c]["ads"] is None]
    if wa_ads and no_ads: sub=f"بعد الإعلانات ({'، '.join(NAME[c] for c in wa_ads)}): {fmt(sum(net(D[c]) for c in wa_ads))} — إعلانات {'، '.join(no_ads)} غير متاحة، فالصافي الشامل غير متاح"
    else: sub="الربح الإداري الصافي غير متاح (إنفاق الإعلانات ناقص)"
if bigv is None: bigv=sum(pre(D[c]) for c in avail if pre(D[c]) is not None)
big=f'<div class="big" style="background:#E3CF98"><div class="l">{bigl}</div><div class="v" style="direction:ltr;color:{"#B3261E" if bigv<0 else "#1B1B1F"}">{fmt(bigv)}</div><div style="font-size:14px;margin-top:6px;color:#555">{sub}</div></div>'
def stat(c):
    r=D[c]
    if r is None: return "لا ملف بيانات"
    if not r["ok"]: return f"التقرير قيد التجهيز في جود ({r['state']}) — غير محتسب"
    return f"{r['state']}" + (" — الإعلانات من جود المباشر" if r.get("adsrc") else " — الإعلانات من الأرقام المرسلة منك" if r["adsv"] else " — الإعلانات غير متاحة في جود")
notes=[f"اليوم: {DAY_AR} بتوقيت الرياض. المصدر: تقارير جود اليومية (finance.pnl.daily + whatsapp.campaigns.daily).",
 "حالة المصادر: "+"، ".join(f"{NAME[c]}: {stat(c)}" for c in NAME)+".",
 "كبش نجد: مصاريف تشغيل 14,576 (تقدير معتمد)؛ الراقي وحلالنا بلا تشغيل، فالمقارنة غير متكافئة في هذا البند. واتساب بسعر 0.25 على الرسائل الواصلة لكل المتاجر."+(" الإعلانات من اتصال جود المباشر بالمنصات (joud-direct-marketing-v1)، الدولار × 3.75." if any((D[c] or {}).get("adsrc") for c in NAME) else " إعلانات كبش نجد من تقريرك المرسل.")+"",
 (("طلبات مستبعدة من التقرير لنقص بيانات الفاتورة/التكلفة (الإيراد والتكلفة أقل من الواقع): "+"، ".join(f"{NAME[c]} {D[c]['excl_orders']} من {D[c]['src_orders']}" for c in NAME if D[c] and D[c].get("src_orders") and D[c]["orders"] is not None and D[c]["excl_orders"]>=1)+".") if any(D[c] and D[c].get("src_orders") and D[c]["orders"] is not None and D[c]["excl_orders"]>=1 for c in NAME) else ""),
 "القيم غير المتاحة لا تُعدّ أصفارًا. * = إجمالي لا يشمل متجرًا واحدًا أو أكثر.","تقرير إداري تقديري وليس إقفالًا محاسبيًا."]
nh="".join(f"<p>{n}</p>" for n in notes)
H=lambda title:f'<div class="hd"><div><h1>{title}</h1><h2>كبش نجد + الراقي + حلالنا — {DAY_AR}</h2><p>{stamp}</p></div><div style="display:flex">{logos}</div></div>'
full=f'<html><head><meta charset="utf-8"><style>{css(t)}{extra}</style></head><body>{H("تقرير الربح والخسارة الشامل اليومي")}{big}{tbl}<div class="notes">{nh}</div></body></html>'
summ=f'<html><head><meta charset="utf-8"><style>{css(t)}{extra}</style></head><body>{H("ملخص الربح والخسارة الشامل")}{big}{tbl}<div class="notes"><p>{notes[3]}</p><p>{notes[4]}</p></div></body></html>'
os.makedirs("/tmp/pnl_html",exist_ok=True); open("/tmp/pnl_html/allday.html","w").write(full); open("/tmp/pnl_html/allday_summary.html","w").write(summ)
print({c:(None if not D[c] else {k:D[c].get(k) for k in ("ok","net","cogs","inst","wa","op","deliv","ads")}) for c in NAME}); print("pre_t",pre_t,"net_t",net_t,"bigv",bigv)
