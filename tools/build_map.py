#!/usr/bin/env python3
"""Generate docs/pdf-src/build-map.html (printable build map). Render to PDF with Chromium."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "pdf-src" / "build-map.html"

# ------------------------------------------------------------------ page 1: backbone SVG
W, H = 1120, 600
BW, BH = 156, 66
ROUTERS = [  # name, x, core port, zone label, switch, color
    ("R-DC", 95, "Fa0/1", "Data Center", "SW-DC", "#6d4bd1"),
    ("R-GOV", 280, "Fa0/2", "City Hall", "SW-GOV", "#8a6d00"),
    ("R-EMS", 465, "Fa0/3", "Emergency", "SW-EMS", "#c62828"),
    ("R-NORTH", 650, "Fa0/4", "North + Hospital 1", "SW-NORTH", "#1f6feb"),
    ("R-EAST", 835, "Fa0/6", "East + Hospital 3", "SW-EAST", "#0f9d73"),
    ("R-SOUTH", 1020, "Fa0/5", "South + Hospital 2", "SW-SOUTH", "#c2541a"),
]
RY, SY = 380, 540
C1, C2 = (400, 225), (720, 225)
EDGE = (560, 95)
ISP = (830, 95)
INET = (1025, 95)


def box(cx, cy, title, lines, color, w=BW, h=BH, model=""):
    x, y = cx - w / 2, cy - h / 2
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#fff" stroke="{color}" stroke-width="2.2"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="9" fill="{color}"/>'
    s += f'<rect x="{x}" y="{y+12}" width="{w}" height="10" fill="{color}"/>'
    s += f'<text x="{cx}" y="{y+16}" class="bt">{title}</text>'
    if model:
        s += f'<text x="{cx}" y="{y+35}" class="bm">{model}</text>'
    for i, ln in enumerate(lines):
        s += f'<text x="{cx}" y="{y+(50 if model else 38)+i*13}" class="bs">{ln}</text>'
    return s


def line(x1, y1, x2, y2, cls="ln"):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}"/>'


def label(x, y, t, cls="pl"):
    return f'<text x="{x}" y="{y}" class="{cls}">{t}</text>'


svg = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">']
# core <-> routers
for name, x, port, *_ in ROUTERS:
    svg.append(line(C1[0], C1[1] + 30, x - 30, RY - BH / 2, "ln c1"))
    svg.append(line(C2[0], C2[1] + 30, x + 30, RY - BH / 2, "ln c2"))
    svg.append(label(x - 44, RY - BH / 2 - 6, "G0/1", "pl c1t"))
    svg.append(label(x + 44, RY - BH / 2 - 6, "G0/2", "pl c2t"))
# core interconnect + edge
svg.append(line(C1[0] + 85, C1[1], C2[0] - 85, C2[1], "ln thick"))
svg.append(label(560, C1[1] - 8, "G0/1 ⟷ G0/1  (Cross-over)", "pl"))
svg.append(line(EDGE[0] - 40, EDGE[1] + 33, C1[0] + 20, C1[1] - 30, "ln c1"))
svg.append(line(EDGE[0] + 40, EDGE[1] + 33, C2[0] - 20, C2[1] - 30, "ln c2"))
svg.append(label(EDGE[0] - 118, EDGE[1] + 70, "G0/0 → CORE1 Fa0/7", "pl c1t"))
svg.append(label(EDGE[0] + 118, EDGE[1] + 70, "G0/1 → CORE2 Fa0/7", "pl c2t"))
svg.append(line(EDGE[0] + 78, EDGE[1], ISP[0] - 78, ISP[1], "ln thick"))
svg.append(label((EDGE[0] + ISP[0]) / 2, EDGE[1] - 8, "G0/2 — G0/0", "pl"))
svg.append(line(ISP[0] + 78, ISP[1], INET[0] - 90, INET[1]))
svg.append(label((ISP[0] + INET[0]) / 2 - 6, ISP[1] - 8, "G0/1", "pl"))
svg.append(box(*C1, "CORE1", ["Fa0/1-7 → routers · G0/1 → CORE2"], "#13233f", w=170, model="3560-24PS"))
svg.append(box(*C2, "CORE2", ["Fa0/1-7 → routers · G0/1 → CORE1"], "#13233f", w=170, model="3560-24PS"))
svg.append(box(*EDGE, "R-EDGE", ["NAT · 203.0.113.1"], "#13233f", model="2911"))
svg.append(box(*ISP, "R-ISP", ["203.0.113.2"], "#555", model="2911"))
svg.append(box(*INET, "SW-INTERNET", ["INTERNET-WEB .10", "INTERNET-PC .20"], "#555", w=176, h=74, model="198.51.100.0/24"))
# routers + switches
for name, x, port, zone, sw, col in ROUTERS:
    hw = " + HWIC-2T" if name in ("R-EMS", "R-NORTH", "R-EAST", "R-SOUTH") else ""
    svg.append(box(x, RY, name, [f"Core port: {port}", zone], col, model="2911" + hw))
    svg.append(line(x, RY + BH / 2, x, SY - 28))
    svg.append(label(x + 4, RY + BH / 2 + 14, "G0/0", "pl lft"))
    svg.append(label(x + 4, SY - 32, "G0/1 (trunk)", "pl lft"))
    svg.append(box(x, SY, sw, ["2960-24TT"], col, h=56))
# emergency mesh (serial) below routers
MY = RY + BH / 2 + 50
xs = {n: x for n, x, *_ in ROUTERS}
mesh = [("R-EMS", "R-NORTH", "S0/0/0", "S0/0/0", 0), ("R-NORTH", "R-EAST", "S0/0/1", "S0/0/0", 0),
        ("R-EAST", "R-SOUTH", "S0/0/1", "S0/0/0", 0), ("R-SOUTH", "R-EMS", "S0/0/1", "S0/0/1", 22)]
for a, b, ia, ib, dy in mesh:
    xa, xb = xs[a], xs[b]
    oa = 46 if xb > xa else -46
    ob = -46 if xb > xa else 46
    if dy:  # long return path drawn lower
        oa, ob = 58, 58
    y = MY + dy
    svg.append(f'<polyline points="{xa+oa},{RY+BH/2} {xa+oa},{y} {xb+ob},{y} {xb+ob},{RY+BH/2}" class="mesh"/>')
    if not dy:
        svg.append(label(xa + oa + 4, y - 5, f"{ia} DCE", "pl ms lft"))
        svg.append(label(xb + ob - 4, y + 12, ib, "pl ms rgt"))
    else:
        svg.append(label(xa + oa - 4, y - 5, f"{ia} DCE", "pl ms rgt"))
        svg.append(label(xb + ob + 4, y + 12, ib, "pl ms lft"))
svg.append("</svg>")
BACKBONE = "\n".join(svg)

# ------------------------------------------------------------------ page 2: access layer
VCOL = {10: "#e53935", 20: "#c62828", 21: "#ef6c00", 22: "#1565c0", 23: "#ad1457", 30: "#8a6d00", 40: "#5e35b1",
        50: "#2e7d32", 60: "#00838f", 70: "#6d4c41", 100: "#37474f", 101: "#d81b60", 110: "#283593", 999: "#cfd5de"}
VNAME = {10: "Hospital", 20: "Ambulance", 21: "Fire", 22: "Police", 23: "Amb. units Wi-Fi", 30: "Traffic",
         40: "CCTV", 50: "Residential", 60: "Public Wi-Fi", 70: "City Admin", 100: "Servers",
         101: "Medical data", 110: "NOC", 999: "Unused (shut)"}


def ports(ranges):
    m = {i: 999 for i in range(1, 25)}
    for v, a, b in ranges:
        for i in range(a, b + 1):
            m[i] = v
    return m


DIST = [(10, 1, 4), (30, 5, 7), (40, 8, 10), (50, 11, 15), (60, 20, 21)]
SITES = [
    ("SW-DC", "R-DC", "10.10", ports([(100, 1, 10), (101, 11, 12), (110, 13, 15)]),
     {1: "DNS<br>.10", 2: "DHCP<br>.11", 3: "WEB<br>.12", 4: "MAIL<br>.13", 5: "SYSLOG<br>.14",
      11: "MEDREC<br>101.10", 13: "NOC-PC"}),
    ("SW-GOV", "R-GOV", "10.20", ports([(70, 1, 5), (30, 6, 10), (40, 11, 15)]),
     {1: "ADMIN-PC", 6: "TCC-PC", 11: "SURV-PC"}),
    ("SW-EMS", "R-EMS", "10.30", ports([(20, 1, 5), (21, 6, 10), (22, 11, 15), (23, 20, 21)]),
     {1: "AMB-PC", 6: "FIRE-PC", 11: "POLICE-PC", 20: "EMS-AP"}),
    ("SW-NORTH", "R-NORTH", "10.41", ports(DIST),
     {1: "H1-PC1", 5: "N-SIGNAL1", 8: "N-CAM1", 11: "N-RES-PC1", 20: "N-AP1", 21: "N-AP2*"}),
    ("SW-SOUTH", "R-SOUTH", "10.42", ports(DIST),
     {1: "H2-PC1", 5: "S-SIGNAL1", 8: "S-CAM1", 11: "S-RES-PC1", 20: "S-AP1"}),
    ("SW-EAST", "R-EAST", "10.43", ports(DIST),
     {1: "H3-PC1", 5: "E-SIGNAL1", 8: "E-CAM1", 11: "E-RES-PC1", 20: "E-AP1"}),
]


def strip(sw, r, net, pm, dev):
    cells = []
    for i in range(1, 25):
        v = pm[i]
        d = dev.get(i, "")
        txt = "#fff" if v != 999 else "#7a8394"
        cells.append(f'<div class="port"><div class="pn" style="background:{VCOL[v]};color:{txt}">{i}</div>'
                     f'<div class="pd">{d}</div></div>')
    used = sorted({v for v in pm.values() if v != 999})
    leg = " ".join(f'<span class="vl"><i style="background:{VCOL[v]}"></i>{v} {VNAME[v]} '
                   f'<b class="en">{net}.{v}.0/24</b></span>' for v in used)
    return (f'<div class="site"><div class="sh"><b>{sw}</b><span class="en">G0/1 trunk → {r} G0/0 · '
            f'Mgmt {net}.99.2</span></div><div class="ports">{"".join(cells)}</div>'
            f'<div class="legend">{leg}</div></div>')


ACCESS = "\n".join(strip(*s) for s in SITES)

HTML = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>Smart City — Build Map</title>
<style>
@page {{ size: A4 landscape; margin: 9mm 10mm 11mm; }}
* {{ box-sizing: border-box; }}
body {{ font-family: "Noto Sans Arabic","DejaVu Sans",sans-serif; color:#1d2433; margin:0; font-size:9.5pt;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
h1,h2 {{ font-family:"Noto Kufi Arabic","Noto Sans Arabic"; margin:0; }}
.en {{ direction:ltr; unicode-bidi:isolate; font-family:"DejaVu Sans"; }}
.top {{ display:flex; align-items:baseline; gap:12px; border-bottom:3px solid #13233f; padding-bottom:4px; margin-bottom:6px; }}
.top h1 {{ font-size:15pt; color:#13233f; }} .top .s {{ color:#5b6475; font-size:9pt; }}
.top .pg {{ margin-inline-start:auto; background:#13233f; color:#fff; border-radius:6px; padding:1px 10px; font-size:8.5pt; }}
svg {{ width:100%; height:128mm; direction:ltr; display:block; }}
svg text {{ font-family:"DejaVu Sans",sans-serif; text-anchor:middle; }}
.bt {{ font-size:12px; font-weight:700; fill:#fff; }} .bm {{ font-size:10px; font-weight:700; fill:#333; }}
.bs {{ font-size:9.5px; fill:#555; }}
.ln {{ stroke:#9aa3b2; stroke-width:1.6; }} .thick {{ stroke:#13233f; stroke-width:3; }}
.c1 {{ stroke:#1f6feb; }} .c2 {{ stroke:#0f9d73; }}
.pl {{ font-size:9.5px; fill:#333; }} .c1t {{ fill:#1f6feb; font-weight:700; }} .c2t {{ fill:#0f9d73; font-weight:700; }}
.lft {{ text-anchor:start; }} .rgt {{ text-anchor:end; }}
.mesh {{ fill:none; stroke:#d32f2f; stroke-width:2.2; stroke-dasharray:6 4; }}
.ms {{ fill:#d32f2f; font-weight:700; font-size:9px; }}
.keys {{ display:flex; gap:18px; flex-wrap:wrap; font-size:8.8pt; margin-top:4px; }}
.keys span {{ display:flex; align-items:center; gap:6px; }}
.k {{ display:inline-block; width:26px; height:0; border-top:3px solid; }}
.notes {{ display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-top:6px; }}
.note {{ background:#f6f8fb; border-radius:8px; padding:6px 10px; font-size:8.6pt; line-height:1.5; }}
.note b {{ font-family:"Noto Kufi Arabic"; }}
.pb {{ break-before:page; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:8px 12px; }}
.site {{ border:1px solid #e3e7ee; border-radius:9px; padding:6px 8px 5px; break-inside:avoid; }}
.sh {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:4px; }}
.sh b {{ font-family:"DejaVu Sans"; font-size:10.5pt; color:#13233f; }} .sh span {{ font-size:8pt; color:#5b6475; }}
.ports {{ display:grid; grid-template-columns:repeat(12,1fr); gap:2px 3px; direction:ltr; }}
.port {{ text-align:center; }}
.pn {{ border-radius:4px; font-family:"DejaVu Sans"; font-weight:700; font-size:8pt; padding:2px 0; }}
.pd {{ font-family:"DejaVu Sans"; font-size:6.6pt; line-height:1.15; height:17px; color:#333; overflow:hidden; }}
.legend {{ display:flex; flex-wrap:wrap; gap:2px 10px; font-size:7.6pt; margin-top:2px; }}
.vl {{ display:inline-flex; align-items:center; gap:4px; }} .vl i {{ width:9px; height:9px; border-radius:2px; display:inline-block; }}
.vl b {{ font-weight:400; color:#5b6475; }}
table {{ width:100%; border-collapse:collapse; font-size:8.6pt; }}
th {{ background:#13233f; color:#fff; font-family:"Noto Kufi Arabic"; font-weight:700; padding:4px 6px; text-align:right; }}
td {{ border-bottom:1px solid #e3e7ee; padding:4px 6px; vertical-align:top; }}
td.ck {{ width:22px; text-align:center; color:#9aa3b2; font-size:11pt; }}
td.t {{ white-space:nowrap; color:#5b6475; }}
.two {{ display:grid; grid-template-columns:1.35fr 1fr; gap:12px; }}
code {{ font-family:"DejaVu Sans Mono"; font-size:7.8pt; background:#f1f3f7; border-radius:3px; padding:0 3px; direction:ltr; unicode-bidi:isolate; }}
</style></head><body>

<div class="top"><h1>خريطة البناء ١: الشبكة الأساسية</h1><span class="s en">Smart City Resilient Network · Backbone</span><span class="pg en">1 / 3</span></div>
{BACKBONE}
<div class="keys">
  <span><i class="k" style="border-color:#1f6feb"></i> وصلة لـ CORE1 من G0/1 (Straight)</span>
  <span><i class="k" style="border-color:#0f9d73"></i> وصلة لـ CORE2 من G0/2 (Straight)</span>
  <span><i class="k" style="border-color:#13233f;border-top-width:4px"></i> Cross-over</span>
  <span><i class="k" style="border-color:#d32f2f;border-top-style:dashed"></i> Emergency Mesh: Serial DCE (ابدأوا التوصيل من الطرف المكتوب جنبه DCE)</span>
</div>
<div class="notes">
  <div class="note"><b>رقم بورت الـ Core:</b> كل راوتر واخد <b>نفس رقم البورت</b> في CORE1 و CORE2، والرقم مكتوب جوه مربع الراوتر (مثلًا R-NORTH على Fa0/4 في الاتنين).</div>
  <div class="note"><b>HWIC-2T:</b> في R-EMS و R-NORTH و R-EAST و R-SOUTH. Physical ← اطفوا الراوتر ← اسحبوا الموديول لأول خانة ← شغلوه. البورتات هتظهر باسم <code>S0/0/0</code> و <code>S0/0/1</code>.</div>
  <div class="note"><b>الكابل بين راوتر وسويتش:</b> Copper Straight-Through. وبين جهازين من نفس النوع (Core↔Core و Edge↔ISP): Copper Cross-Over.</div>
</div>

<div class="pb"></div>
<div class="top"><h1>خريطة البناء ٢: السويتشات والأجهزة</h1><span class="s en">Access layer · port → VLAN → device</span><span class="pg en">2 / 3</span></div>
<div class="grid">{ACCESS}</div>
<div class="notes">
  <div class="note"><b>القراءة:</b> كل مربع = بورت <code>Fa0/رقم</code>، ولونه = الـ VLAN. الاسم اللي تحته هو الجهاز اللي يتوصل فيه. البورتات الرمادي مقفولة.</div>
  <div class="note"><b>Wireless:</b> <code>N-AP1 / S-AP1 / E-AP1</code>: SSID <code>CITY-FREE-WIFI</code> وكلمة السر <code>Welcome2City</code>، ومعاهم موبايل لكل AP. و <code>EMS-AP</code>: SSID <code>EMS-UNITS</code> وكلمة السر <code>Ems@Secure2026</code>، ومعاه تابلت <code>AMB-UNIT1</code>. أما <code>N-AP2*</code> فبيتحط في سيناريو 7 بس.</div>
  <div class="note"><b>Static IP:</b> السيرفرات بس (مكتوب تحت كل واحد)، و <code>INTERNET-WEB</code> و <code>INTERNET-PC</code>. أي جهاز تاني يتعمل <b>DHCP</b>.</div>
</div>

<div class="pb"></div>
<div class="top"><h1>خريطة البناء ٣: خطوات البناء السريع</h1><span class="s">شخص واحد ← 4 لـ 6 ساعات</span><span class="pg en">3 / 3</span></div>
<div class="two">
<table>
<tr><th></th><th>الخطوة</th><th>الوقت</th></tr>
<tr><td class="ck">☐</td><td><b>1. الأجهزة الأساسية:</b> 8 راوتر 2911 و 2 سويتش 3560 و 7 سويتش 2960، وسمّوهم (صفحة 1). ركبوا HWIC-2T في الـ 4 راوترات.</td><td class="t">30 د</td></tr>
<tr><td class="ck">☐</td><td><b>2. توصيل الـ Backbone</b> حسب صفحة 1. التوصيلات الأساسية 23 كابل، والـ Serial 4.</td><td class="t">30 د</td></tr>
<tr><td class="ck">☐</td><td><b>3. الصقوا الكونفيج</b> من <code>configs/</code> بالترتيب ده:<br><span class="en">CORE1, CORE2 → R-DC, R-GOV, R-EMS, R-NORTH, R-EAST, R-SOUTH → R-EDGE, R-ISP → SW-*</span><br>بعد كده اعملوا Fast Forward، وعلى CORE1 أمر <code>show ip ospf neighbor</code> لازم يطلع 8 جيران.</td><td class="t">45 د</td></tr>
<tr><td class="ck">☐</td><td><b>4. الـ Data Center:</b> 5 سيرفرات و MEDREC و NOC-PC. اعملوا Static IP للسيرفرات، وظبطوا الخدمات (الجدول اللي جنبه).</td><td class="t">45 د</td></tr>
<tr><td class="ck">☐</td><td><b>5. حي الشمال كامل:</b> 4 PCs و AP وموبايل على SW-NORTH حسب صفحة 2، وكلهم DHCP.</td><td class="t">20 د</td></tr>
<tr><td class="ck">☐</td><td><b>6. نسخ الحي ⚡:</b> حددوا الأجهزة الطرفية والـ AP والموبايل بتوع الشمال (<b>من غير السويتش</b>)، وانسخوهم بـ <span class="en">Ctrl+C</span> والصقوهم بـ <span class="en">Ctrl+V</span>، وبعدين وصلوهم بـ SW-SOUTH بنفس أرقام البورتات. اعملوا نفس الحاجة لـ SW-EAST، وغيروا الأسماء.</td><td class="t">30 د</td></tr>
<tr><td class="ck">☐</td><td><b>7. City Hall والطوارئ:</b> 3 PCs في كل واحد، و EMS-AP والتابلت.</td><td class="t">20 د</td></tr>
<tr><td class="ck">☐</td><td><b>8. الإنترنت:</b> SW-INTERNET و INTERNET-WEB و INTERNET-PC (Static).</td><td class="t">10 د</td></tr>
<tr><td class="ck">☐</td><td><b>9. الإيميل</b> على الأجهزة اللي هتستخدمه في سيناريو 1 (حوالي 8 أجهزة).</td><td class="t">20 د</td></tr>
<tr><td class="ck">☐</td><td><b>10. اختبار Scenario 0</b> (من <code>docs/02</code>) واحفظوا <code>SmartCity_v1.pkt</code>.</td><td class="t">20 د</td></tr>
</table>
<table>
<tr><th></th><th>الإعدادات اللي بالماوس (خطوة 4)</th></tr>
<tr><td class="ck">☐</td><td><b>DNS</b> <code>10.10.100.10</code> ← Services ← DNS ON، وضيفوا 6 سجلات A:<br><code>www.smartcity.gov 10.10.100.12</code><br><code>mail.smartcity.gov 10.10.100.13</code><br><code>log.smartcity.gov 10.10.100.14</code><br><code>iot.smartcity.gov 10.10.100.15</code><br><code>medrec.smartcity.gov 10.10.101.10</code><br><code>www.internet.com 198.51.100.10</code></td></tr>
<tr><td class="ck">☐</td><td><b>DHCP</b> <code>10.10.100.11</code> ← 5 pools للشمال بس. الـ Gateway بتاع كل واحد <code>10.41.X.1</code>، والـ Start <code>10.41.X.100</code>، والـ DNS <code>10.10.100.10</code>، والقيم X هي 10 و 30 و 40 و 50 و 60. وعدّلوا serverPool.</td></tr>
<tr><td class="ck">☐</td><td><b>WEB</b> <code>.12</code> و <b>MEDREC</b> <code>10.10.101.10</code> ← HTTP ← عدلوا index.html.</td></tr>
<tr><td class="ck">☐</td><td><b>MAIL</b> <code>.13</code> ← EMAIL ← Domain <code>smartcity.gov</code>، والمستخدمين: ambulance, fire, police, hospital1, hospital2, hospital3, traffic, cctv, admin, noc, citizen1, citizen2. كلمة السر <code>1234</code> لكلهم.</td></tr>
<tr><td class="ck">☐</td><td><b>SYSLOG-NTP</b> <code>.14</code> ← SYSLOG ON، و NTP ON.</td></tr>
<tr><td class="ck">☐</td><td>اقفلوا HTTP على أي سيرفر مش Web.</td></tr>
<tr><td class="ck">☐</td><td>كل السيرفرات: الـ Gateway هو <code>10.10.100.1</code> (و MEDREC هو <code>10.10.101.1</code>)، والـ DNS <code>10.10.100.10</code>.</td></tr>
</table>
</div>
<div class="notes">
  <div class="note"><b>اللصق:</b> افتحوا ملف الجهاز وانسخوه كله، وفي تاب CLI اضغطوا Enter وبعدين كليك يمين واختاروا Paste. لو حصلت أخطاء كتير، الصقوه على أجزاء.</div>
  <div class="note"><b>الحفظ:</b> Ctrl+S بعد كل خطوة، ونسخة جديدة كل ساعة (<span class="en">v1, v2, v3</span>).</div>
  <div class="note"><b>لو اتزنقتوا:</b> اعملوا Screenshot للأمر والرسالة وابعتوها.</div>
</div>
</body></html>
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(HTML)
print("wrote", OUT)
