"""Consolidated 3-store period P&L. usage: python3 render_pnl_all_period.py 2026-12-01 2026-12-08 (run render_pnl_period.py per store first)."""
import sys, json
S, E = sys.argv[1], sys.argv[2]
s = open("/home/user/kabsh-najd-operations/reports/render_pnl_all_day.py").read()
s = s.replace('DAY=sys.argv[1] if len(sys.argv)>1 else "2026-11-29"', f'DAY="{E}"')
s = s.replace('D={co:load(co) for co in NAME}', f'D={{co:json.load(open(SCR+"period_"+co+"_{S}_{E}.json")) for co in NAME}}')
s = s.replace('DAY_AR=f"{DN} {MN} {DAY[:4]}"', f'DAY_AR="1–{int(E[-2:])} {{MN}} 2026"'.replace("{MN}", "ديسمبر"))
s = s.replace("تقرير الربح والخسارة الشامل اليومي", "تقرير الربح والخسارة الشامل المجمّع").replace("ملخص الربح والخسارة الشامل", "ملخص الربح والخسارة الشامل المجمّع")
s = s.replace("اليوم: {DAY_AR} بتوقيت الرياض. المصدر: تقارير جود اليومية", "الفترة: {DAY_AR} بتوقيت الرياض (8 أيام). المصدر: تقارير جود اليومية")
s = s.replace("مصاريف تشغيل 14,576 (تقدير معتمد)", "مصاريف تشغيل 14,576 يوميًا (تقدير معتمد)")
s = s.replace("allday", "allperiod")
exec(compile(s, "all_period", "exec"))
