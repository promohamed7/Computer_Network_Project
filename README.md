# 🏙️ Smart City Resilient Network — شبكة المدينة الذكية المرنة

**مشروع مادة Computer Network — CCS311**
الأداة: **Cisco Packet Tracer 8.2 أو أحدث**

---

## 1) الفكرة بعد التحديث (الفكرة الأصلية + أفكار الريكورد)

الفكرة الأساسية زي ما هي: **شبكة لمدينة ذكية كاملة** بتربط الخدمات الحيوية، وبتفضل شغالة وقت الحوادث وانقطاع أجزاء منها.
ضفنا عليها **3 أفكار من الريكورد**، واتحولت لمكونات حقيقية جوه نفس الشبكة:

| فكرة الريكورد | اتحولت لإيه في المشروع | بنطبقها إزاي في Packet Tracer |
|---|---|---|
| ① اكتشاف المناطق اللي الـ Wi-Fi فيها ضعيف أو ميت | **Wi-Fi Coverage Audit**: كل منطقة فيها Public Wi-Fi، ونثبت إن فيه "منطقة ميتة" ونحلها بـ Access Point تاني | الـ Physical View + المسافة بين الموبايل والـ AP + حالة الاتصال في الـ Wireless tab |
| ② **Network Guardian**: يراقب الترافيك، ولو فيه حاجة مش طبيعية أو محاولات دخول متكررة يبلغ المسؤول | **مركز مراقبة NOC** في الـ Data Center: كل الأجهزة بتبعت Logs لـ Syslog Server، ومحاولات الدخول الغلط بتتقفل تلقائي، وأي جهاز غريب يتوصل بيتقفل البورت بتاعه | Syslog + NTP + SSH + `login block-for` + Port Security + ACL `log` + SNMP |
| ③ لما يحصل حريق أو كارثة والشبكة تتقطع، الأجزاء تفضل توصل لبعض بمسارات بديلة | **Emergency Mesh Ring**: حلقة احتياطية بين مناطق الطوارئ والمستشفيات بعيد عن مركز المدينة، فلو المركز كله وقع، المستشفيات والإسعاف يفضلوا متصلين | وصلات Serial إضافية + OSPF بيحول لوحده للمسار البديل |

### المدينة فيها إيه؟

| المكان | الشبكات (VLANs) جواه |
|---|---|
| **Data Center** مركزي | Servers (DNS, DHCP, Web, Email, Syslog/NTP) — Medical Records Server — **NOC (Network Guardian)** |
| **City Hall** | City Administration — **Traffic Control Center** — **CCTV Surveillance Center** |
| **Emergency Services** | مركز الإسعاف المركزي — الدفاع المدني والإطفاء — الشرطة — Wi-Fi لوحدات الإسعاف |
| **North District** | **Hospital 1** — Residential — Traffic signals — CCTV cameras — Public Wi-Fi |
| **South District** | **Hospital 2** — نفس الشبكات |
| **East District** | **Hospital 3** — نفس الشبكات |
| **Internet** | ISP + Web server خارجي |

### التقنيات المستخدمة

OSPF · VLANs + Inter-VLAN Routing (Router-on-a-Stick) · DHCP (Server + Relay للشمال، وعلى الراوترات لباقي المناطق) · DNS · Email (SMTP/POP3) · HTTP · Standard & Extended ACLs · NAT (PAT + Static NAT) · Redundant Links · Multiple Routers · Layer-3 Core · Wireless (WPA2) · SSH · Port Security · Syslog · NTP · SNMP · (QoS في التصميم والتقرير)

---

## 2) ربط المشروع بالمحاضرات والسكاشن

| اللي في المشروع | مكانه في المادة |
|---|---|
| End devices / Intermediate devices / Media | Lecture 1, Lecture 2 |
| Topology diagram (Physical & Logical) — Star / **Mesh** / **Tree-Hierarchical** | Lecture 2 (Classification based on topology) |
| Client-Server (السيرفرات في الـ Data Center) — LAN / WAN / Internet | Lecture 3 |
| **المتطلبات الأربعة للشبكة الموثوقة: Fault Tolerance, Scalability, QoS, Security** — Packet switching | Lecture 3 (Network Architecture) — **المشروع كله مبني يثبتهم** |
| OSI & TCP/IP + Encapsulation (بنشوفها في Simulation mode) | Lecture 5, Section 4 |
| IP vs MAC addressing، Converged network، BYOD (Public Wi-Fi) | Lecture 6 |
| DNS, DHCP, HTTP, SMTP, POP3 + أرقام البورتات المستخدمة في الـ ACLs | Lecture 7 |
| TCP/UDP (DNS & DHCP = UDP، Web & Email = TCP) | Lecture 9 |
| Hostname, passwords, banner, `service password-encryption`, SVI, `write memory` | Tut2 (Configure Initial Switch Settings) |
| Basic connectivity + IP على الأجهزة | Tut3 (Implement Basic Connectivity) |
| Router interfaces, `show ip interface brief`, Serial | Connect a Router to a LAN |
| DHCP Server + `ip helper-address` | Lab DHCP (DHCPv4 & DHCP Relay) |
| VLANs + Trunk + **Router-on-a-Stick** | VLAN Configuration & Inter-VLAN Routing |

**حاجات من بره المحاضرات** (مسموح زي ما قلتوا): OSPF، ACLs، NAT، SSH/Port-security، Syslog/NTP، Layer-3 switch. كلها مشروحة في الملفات دي بالأوامر.

> ⚠️ ملاحظة: في الملف المضغوط اللي اتبعت، **Lecture 4 و Lecture 8 و CCS311_Tut1_sheet1_solved** ناقصين/بايظين ومش بيتفتحوا. لو فيهم حاجة مهمة (غالبًا Lecture 8 فيها DNS/DHCP)، ابعتوهم تاني وهنحدث الجدول.

---

## 3) التصميم (Topology)

تصميم **Hierarchical**: Core ← Distribution (راوتر لكل منطقة) ← Access (سويتش لكل منطقة).

```mermaid
graph TD
    INET[Internet Web Server<br/>198.51.100.10] --- ISP[R-ISP]
    ISP --- EDGE[R-EDGE<br/>NAT]
    EDGE --- C1[CORE1<br/>L3 Switch 3560]
    EDGE --- C2[CORE2<br/>L3 Switch 3560]
    C1 === C2
    C1 --- DC[R-DC] & GOV[R-GOV] & EMS[R-EMS] & N[R-NORTH] & S[R-SOUTH] & E[R-EAST]
    C2 --- DC & GOV & EMS & N & S & E
    EMS -. Emergency Mesh .- N
    N -. Emergency Mesh .- E
    E -. Emergency Mesh .- S
    S -. Emergency Mesh .- EMS
    DC --- SWDC[SW-DC: Servers / MedRecords / NOC]
    GOV --- SWGOV[SW-GOV: Admin / Traffic Center / CCTV Center]
    EMS --- SWEMS[SW-EMS: Ambulance / Fire / Police / Units Wi-Fi]
    N --- SWN[SW-NORTH: Hospital 1 / Residential / Traffic / CCTV / Wi-Fi]
    S --- SWS[SW-SOUTH: Hospital 2 / ...]
    E --- SWE[SW-EAST: Hospital 3 / ...]
```

- **الخطوط العادية** = Gigabit/FastEthernet (المسار الأساسي، OSPF cost = 1).
- **الخطوط المنقطة** = Serial (المسار الاحتياطي، OSPF cost = 64)، OSPF مش هيستخدمها غير لما المسار الأساسي يقع.
- كل منطقة متوصلة بـ **CORE1 و CORE2 الاتنين** (Redundancy).

التفاصيل الكاملة للعناوين والسيرفرات: **[docs/01-addressing-and-services.md](docs/01-addressing-and-services.md)**
السيناريوهات وطريقة اختبارها: **[docs/02-scenarios-and-testing.md](docs/02-scenarios-and-testing.md)**
أوامر كل جهاز جاهزة للنسخ: **[configs/](configs/)**

---

## 4) قائمة الأجهزة (اللي هتسحبوه في Packet Tracer)

| الاسم | الموديل في PT | ملاحظات |
|---|---|---|
| CORE1, CORE2 | **3560-24PS** (Multilayer Switch) | Core layer |
| R-EDGE, R-ISP, R-DC, R-GOV | **2911** Router | |
| R-EMS, R-NORTH, R-SOUTH, R-EAST | **2911** Router + موديول **HWIC-2T** | الموديول عشان وصلات الـ Emergency Mesh |
| SW-DC, SW-GOV, SW-EMS, SW-NORTH, SW-SOUTH, SW-EAST | **2960-24TT** | Access layer |
| SW-INTERNET | 2960 أي واحد | من غير كونفيج |
| DNS, DHCP, WEB, MAIL, SYSLOG-NTP, MEDREC, INTERNET-WEB | **Server-PT** | |
| PCs | **PC-PT** | 2 مستشفى + 2 سكني + 1 Traffic signal + 1 CCTV camera في كل منطقة، و 2 في كل VLAN في City Hall والطوارئ، و 1 NOC، و 1 Internet PC |
| Access Points | **AccessPoint-PT** | 2 لكل منطقة (Public Wi-Fi) + 1 للإسعاف |
| Wireless clients | **Smartphone-PT / TabletPC-PT** | 2 لكل منطقة + 2 وحدات إسعاف |

> عشان المشروع يبان "مدينة"، سمّوا الأجهزة بأسماء واضحة (مثال: `H1-PC1`, `N-RES-PC1`, `N-CAM1`, `N-SIGNAL1`, `AMB-UNIT1`) واعملوا **Clusters** أو **Notes/Rectangles** ملونة لكل منطقة.

### خريطة البورتات في سويتشات المناطق (SW-NORTH / SW-SOUTH / SW-EAST)

| البورتات | VLAN | الأجهزة |
|---|---|---|
| G0/1 | Trunk | للراوتر G0/0 |
| Fa0/1-4 | 10 Hospital | PCs المستشفى (عليهم Port Security) |
| Fa0/5-7 | 30 Traffic | Traffic signals |
| Fa0/8-10 | 40 CCTV | كاميرات |
| Fa0/11-15 | 50 Residential | البيوت |
| Fa0/20-21 | 60 Public Wi-Fi | الـ 2 Access Points |
| الباقي | 999 | مقفولة (Security) |

| السويتش | البورتات |
|---|---|
| SW-GOV | Fa0/1-5 = VLAN 70 Admin · Fa0/6-10 = VLAN 30 Traffic Control Center · Fa0/11-15 = VLAN 40 Surveillance Center |
| SW-EMS | Fa0/1-5 = VLAN 20 Ambulance · Fa0/6-10 = VLAN 21 Fire · Fa0/11-15 = VLAN 22 Police · Fa0/20-21 = VLAN 23 AP الإسعاف |
| SW-DC | Fa0/1-10 = VLAN 100 Servers · Fa0/11-12 = VLAN 101 Medical Records · Fa0/13-15 = VLAN 110 NOC |

### جدول التوصيل (Cabling)

| من | إلى | الكابل |
|---|---|---|
| كل راوتر منطقة G0/0 | سويتش المنطقة G0/1 | Copper Straight-Through |
| كل راوتر منطقة G0/1 | CORE1 (البورت في الجدول تحت) | Copper Straight-Through |
| كل راوتر منطقة G0/2 | CORE2 (نفس رقم البورت) | Copper Straight-Through |
| CORE1 G0/1 | CORE2 G0/1 | Copper **Cross-Over** |
| R-EDGE G0/0 / G0/1 | CORE1 Fa0/7 / CORE2 Fa0/7 | Straight-Through |
| R-EDGE G0/2 | R-ISP G0/0 | Copper **Cross-Over** |
| R-ISP G0/1 | SW-INTERNET | Straight-Through |
| R-EMS S0/0/0 | R-NORTH S0/0/0 | **Serial DCE** (ابدأ من R-EMS) |
| R-NORTH S0/0/1 | R-EAST S0/0/0 | Serial DCE (ابدأ من R-NORTH) |
| R-EAST S0/0/1 | R-SOUTH S0/0/0 | Serial DCE (ابدأ من R-EAST) |
| R-SOUTH S0/0/1 | R-EMS S0/0/1 | Serial DCE (ابدأ من R-SOUTH) |
| PCs / Servers / APs | السويتش حسب خريطة البورتات | Straight-Through |

بورتات الـ Core (نفس الرقم في CORE1 و CORE2):
`Fa0/1 = R-DC` · `Fa0/2 = R-GOV` · `Fa0/3 = R-EMS` · `Fa0/4 = R-NORTH` · `Fa0/5 = R-SOUTH` · `Fa0/6 = R-EAST` · `Fa0/7 = R-EDGE`

---

## 5) خطوات التنفيذ في Packet Tracer (بالترتيب)

### المرحلة 1 — تجهيز الأجهزة
1. افتحوا PT واعملوا ملف جديد `SmartCity.pkt`، واحفظوا كل شوية (**Ctrl+S**)، ويفضل نسخة باسم جديد بعد كل مرحلة.
2. اسحبوا الأجهزة من الجدول اللي فوق، وغيروا الـ **Display Name** لكل جهاز.
3. **تركيب HWIC-2T** في R-EMS, R-NORTH, R-SOUTH, R-EAST:
   الراوتر ← تاب **Physical** ← اقفلوا زرار الـ Power ← اسحبوا **HWIC-2T** لأول خانة فاضية ← شغلوا الـ Power تاني.
4. الموبايلات/التابلت فيها Wireless جاهز، مش محتاجة موديول.

### المرحلة 2 — التوصيل
5. وصلوا حسب **جدول التوصيل**. استنوا لحد ما اللمبات تبقى خضرا (أو اضغطوا **Fast Forward Time**).

### المرحلة 3 — كونفيج الأجهزة الشبكية (Copy/Paste)
6. لكل جهاز: افتحوه ← **CLI** ← اضغطوا Enter ← انسخوا محتوى الملف بتاعه من فولدر `configs/` والصقوه.
   الأفضل تلصقوه **على أجزاء** (كل block لوحده) عشان الـ CLI في PT ساعات بيبوظ مع اللصق الطويل.
7. الترتيب المقترح:
   1. `CORE1.txt`, `CORE2.txt`
   2. `R-DC.txt`, `R-GOV.txt`, `R-EMS.txt`, `R-NORTH.txt`, `R-SOUTH.txt`, `R-EAST.txt`
   3. `R-EDGE.txt`, `R-ISP.txt`
   4. كل السويتشات `SW-*.txt`
8. لو سطر طلع `% Invalid input` على موديل معين (زي `login block-for` أو `ntp server` على السويتش في بعض نسخ PT)، كملوا عادي. ده سطر إضافي مش أساسي.

> كلمات السر: enable secret = `City@2026` · console = `cisco` · SSH user = `admin` / `Admin@2026`
> لو عايزين تغيروا أي IP أو VLAN: عدلوا `tools/generate_configs.py` وشغلوا `python3 tools/generate_configs.py`، والملفات كلها هتتعمل من الأول.

### المرحلة 4 — السيرفرات
9. اعملوا Static IP لكل سيرفر وظبطوا الخدمات زي ما هو مكتوب في **[docs/01-addressing-and-services.md](docs/01-addressing-and-services.md)**:
   DHCP pools الشمال (5) ← DNS records ← Email accounts ← Web pages ← Syslog & NTP.

### المرحلة 5 — الأجهزة الطرفية والـ Wireless
10. كل الـ PCs: **Desktop ← IP Configuration ← DHCP** (الشمال بياخد من الـ DHCP Server عن طريق الـ Relay، والباقي من الراوتر بتاع منطقته).
11. الـ Access Points: **Config ← Port 1** ← SSID وكلمة السر:
    - Public Wi-Fi في كل منطقة: SSID = `CITY-FREE-WIFI` ، WPA2-PSK = `Welcome2City`
    - الإسعاف: SSID = `EMS-UNITS` ، WPA2-PSK = `Ems@Secure2026`
12. الموبايلات: **Config ← Wireless0** ← نفس الـ SSID والـ Password ← IP = DHCP.

### المرحلة 6 — التأكد
13. على أي راوتر:
    ```
    show ip interface brief
    show ip ospf neighbor
    show ip route ospf
    show access-lists
    ```
    على السويتش: `show vlan brief` و `show interfaces trunk` و `show port-security`.
    على R-EDGE: `show ip nat translations`.
14. من أي PC سكني: `ping www.smartcity.gov` ← وافتحوا الـ Web Browser على `www.smartcity.gov` و `www.internet.com`.

### المرحلة 7 — السيناريوهات
15. نفذوا السيناريوهات من **[docs/02-scenarios-and-testing.md](docs/02-scenarios-and-testing.md)**، وصوروا Screenshots، أو اعملوا فيديو بالـ **Simulation mode** للعرض.

---

## 6) سياسة الأمان باختصار (مين يكلم مين)

| من ↓ / إلى → | Hospitals | Medical Records | EMS / Police | Traffic Network | CCTV Center | Servers (DNS/Web/Mail) | Internet |
|---|---|---|---|---|---|---|---|
| Hospitals | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| Ambulance (center + units) | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ |
| Fire / Police | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| **Public Wi-Fi** | ❌ | ❌ | ❌ | ❌ | ❌ | DNS + Web + Mail بس | ✅ |
| Residential | ❌ | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| **Traffic (center + signals)** | ❌ | ❌ | ❌ | ✅ | ❌ | DNS + Web + Mail بس | ❌ |
| CCTV cameras | ❌ | ❌ | ❌ | ❌ | ✅ | DNS بس | ❌ |
| NOC (Guardian) | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ + الوحيد اللي يعمل SSH على الأجهزة |

ACLs اللي بتعمل ده: `WIFI-IN`, `TRAFFIC-IN`, `CCTV-IN` (Extended، قريب من المصدر) و `HOSP-PROTECT`, `MEDDATA-PROTECT` (Standard، قريب من الهدف) و `access-list 10` على الـ VTY.

---

## 7) QoS

Packet Tracer مش بيدعم QoS بشكل كامل (أوامر `class-map / policy-map` محدودة جدًا ومش بتأثر فعليًا على المحاكاة)، فـ QoS بيتكتب في **التقرير كجزء من التصميم**:
- أولوية 1: ترافيك الإسعاف والمستشفيات (VLAN 10, 20, 23) — مثلًا DSCP EF/AF41.
- أولوية 2: الشرطة والإطفاء والـ CCTV.
- أولوية أقل: السكني والـ Public Wi-Fi.
وده بيكمل **المتطلب الرابع للشبكة الموثوقة** من Lecture 3.

---

## 8) هيكل الريبو

```
README.md                          ← الفكرة + التصميم + خطوات التنفيذ
docs/01-addressing-and-services.md ← جداول العناوين + DHCP pools + DNS + Mail + السيرفرات
docs/02-scenarios-and-testing.md   ← السيناريوهات السبعة بالخطوات والنتيجة المتوقعة
docs/03-report-structure.md        ← هيكل التقرير + هيكل العرض (مين يكتب ومين يتكلم)
docs/04-team-plan.md               ← تقسيم الشغل على الـ 10 (3 فرق: 5 + 3 + 2) + الجدول الزمني
docs/05-start-here.md              ← ابدأ من هنا: تجهيز الفريق + أول Milestone صغير بالاختبارات
docs/Team-Plan.pdf                 ← نفس التقسيم في PDF للطباعة/المشاركة (المصدر: docs/pdf-src/team-plan.html)
docs/Build-Map.pdf                 ← خريطة البناء: كل جهاز وكابل وبورت + خطوات البناء السريع (المصدر: tools/build_map.py)
configs/*.txt                      ← أوامر CLI جاهزة لكل جهاز
tools/generate_configs.py          ← سكربت بيطلع الـ configs (عدّل فيه وشغّله)
```
