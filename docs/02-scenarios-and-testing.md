# السيناريوهات وطريقة الاختبار

كل سيناريو مكتوب: **الهدف ← الخطوات في PT ← النتيجة المتوقعة ← الأوامر اللي تثبت**.
للعرض: استخدموا **Simulation mode** (الزرار تحت يمين) وفلتروا البروتوكول (ICMP / HTTP / SMTP / POP3 / DNS / OSPF / Syslog) عشان الدكتور يشوف الباكت ماشية فين.

> قبل أي سيناريو: اضغطوا **Fast Forward Time** كذا مرة لحد ما OSPF يستقر وكل الأجهزة تاخد IP.

---

## Scenario 0 — Baseline (الشبكة شغالة)

| الاختبار | من | الأمر | المتوقع |
|---|---|---|---|
| DHCP | أي PC | `ipconfig` | IP من الـ Pool الصح (مثال N-RES-PC1 = `10.41.50.10x`) |
| DNS + Web | N-RES-PC1 | Web Browser ← `www.smartcity.gov` | صفحة Smart City Portal |
| Internet + PAT | N-RES-PC1 | Browser ← `www.internet.com` | صفحة الإنترنت، وعلى R-EDGE: `show ip nat translations` يبين الترجمة |
| Static NAT | INTERNET-PC | Browser ← `http://203.0.113.10` | بوابة المدينة من بره |
| OSPF | R-NORTH | `show ip ospf neighbor` | 4 جيران: CORE1, CORE2 (Ethernet) + R-EMS, R-EAST (Serial) |
| Routing | R-NORTH | `show ip route ospf` | شبكات كل المناطق، وأغلبها جاية عن طريق 172.16.1.13 **و** 172.16.2.13 (Load balancing على الـ Core الاتنين) |
| VLAN/Trunk | SW-NORTH | `show vlan brief` / `show interfaces trunk` | الـ VLANs على البورتات الصح، و G0/1 trunk |

---

## Scenario 1 — حادث في منطقة الشمال (Emergency Coordination)

**الهدف:** نثبت إن شبكة المنطقة بتوصل لمركز الطوارئ والمستشفى، والجهات بتنسق مع بعض.

**القصة:** حادثة عربية في الـ North District. الكاميرا والمواطن بيبلغوا ← الإسعاف بيبلغ المستشفى والشرطة والمرور ← وحدة الإسعاف والمستشفى بيفتحوا ملف المريض.

**الخطوات:**
1. **البلاغ:** من `N-RES-PC1` (citizen1) أو من موبايل على الـ Public Wi-Fi (citizen2): Email ← Compose ← To: `ambulance@smartcity.gov` ← Subject: `Accident - North District` ← Send.
2. **CCTV:** من PC الـ Surveillance Center (cctv): `ping` الكاميرا `N-CAM1` (بنتأكد إن المركز شايف كاميرات المنطقة) ← وبعدها Email لـ `ambulance` و `police`.
3. **مركز الإسعاف:** من PC الإسعاف (ambulance): Receive ← يقرأ البلاغ ← يبعت Email لـ `hospital1` (أقرب مستشفى)، `police`، و `traffic` (يفتحوا الطريق للإسعاف).
4. **المستشفى:** من `H1-PC1`: Receive ← وبعدين Browser ← `medrec.smartcity.gov` (يجهز ملف المريض).
5. **وحدة الإسعاف:** من `AMB-UNIT1` (تابلت على Wi-Fi `EMS-UNITS`): Browser ← `medrec.smartcity.gov` ، و `ping` لـ `H1-PC1`.
6. **المرور:** من PC الـ Traffic Control Center: Receive ← `ping` لإشارة المرور `N-SIGNAL1` (التحكم في الإشارة).

**المتوقع:** كل الخطوات تنجح. في Simulation mode هتشوفوا الـ SMTP رايح لـ `10.10.100.13` و الـ POP3 راجع، والـ HTTP لـ MEDREC.

---

## Scenario 2 — Network Failure (وصلة رئيسية تتعطل)

**الهدف:** الوصلة بين منطقة الشمال ومركز المدينة تقع، والشبكة تحول لمسار بديل لوحدها (Fault Tolerance).

**الخطوات:**
1. من `N-RES-PC1`: `tracert 10.10.100.12` ← هتلاقوا أول hop `10.41.50.1` وبعدها `172.16.1.13` (CORE1) أو `172.16.2.13` (CORE2).
2. ابدأوا ping مستمر: `ping -t 10.10.100.12` (لو `-t` مش شغال في نسختكم، كرروا `ping` عادي).
3. اقطعوا الوصلة: على R-NORTH
   ```
   configure terminal
   interface g0/1
   shutdown
   ```
   (أو امسحوا الكابل بين R-NORTH و CORE1 بأداة **Delete**).
4. `tracert 10.10.100.12` تاني.

**المتوقع:**
- ممكن Request timed out واحدة أو اتنين بس، وبعدين الـ ping يكمل.
- الـ tracert بقى عن طريق `172.16.2.13` (CORE2) بس.
- `show ip route ospf` على R-NORTH: كل الشبكات بقت via `172.16.2.13`.
- على سيرفر **SYSLOG**: رسائل `%LINK-5-CHANGED` و `%OSPF-5-ADJCHG ... FULL to DOWN` ← ده الـ Network Guardian بيبلغ.
5. رجعوا الوصلة: `no shutdown`.

---

## Scenario 3 — Security Breach Simulation (Wi-Fi يحاول يدخل على المستشفى)

**الهدف:** جهاز على الـ Public Wi-Fi يحاول يوصل لشبكة المستشفى والسجلات الطبية، ويتمنع، وفي نفس الوقت يفضل ليه إنترنت وخدمات عامة.

**الخطوات** (من موبايل `N-PHONE1` على `CITY-FREE-WIFI`):
| المحاولة | الأمر | المتوقع |
|---|---|---|
| يوصل للمستشفى | `ping 10.41.10.100` (IP بتاع H1-PC1) | ❌ `Destination host unreachable` من `10.41.60.1` |
| يوصل للسجلات الطبية | Browser ← `medrec.smartcity.gov` | ❌ Request Timeout |
| يوصل للشرطة | `ping 10.30.22.100` | ❌ |
| بوابة المدينة | Browser ← `www.smartcity.gov` | ✅ |
| إنترنت | Browser ← `www.internet.com` | ✅ |
| بلاغ طوارئ | Email لـ `ambulance@smartcity.gov` | ✅ |

**وزيادة (Defense in depth):**
- من `N-RES-PC1` (سكني): Browser ← `medrec.smartcity.gov` ← ❌ (اتمنع بـ `MEDDATA-PROTECT` على R-DC).
- من PC الشرطة: `medrec.smartcity.gov` ← ❌ (الشرطة ملهاش صلاحية على الملفات الطبية) لكن `ping` لـ H1-PC1 ← ✅.

**الإثبات:** على R-NORTH: `show access-lists WIFI-IN` ← عداد الـ matches بيزيد على سطر `deny ip any 10.0.0.0 0.255.255.255 log`.
على R-DC: `show access-lists MEDDATA-PROTECT`.

---

## Scenario 4 — Traffic Network Isolation

**الهدف:** شبكة المرور (المركز + الإشارات) معزولة عن الشبكات الحساسة، وكل شبكة ليها صلاحيات محددة.

| من | إلى | المتوقع |
|---|---|---|
| Traffic Control Center PC | `N-SIGNAL1` / `S-SIGNAL1` / `E-SIGNAL1` | ✅ |
| Traffic Control Center PC | H1-PC1 (مستشفى) | ❌ |
| Traffic Control Center PC | Police PC / Ambulance PC | ❌ |
| Traffic Control Center PC | `medrec.smartcity.gov` | ❌ |
| Traffic Control Center PC | `www.internet.com` | ❌ (شبكة المرور ملهاش إنترنت) |
| Traffic Control Center PC | `www.smartcity.gov` + Email | ✅ (الخدمات اللي محتاجها بس) |
| `N-SIGNAL1` | H1-PC1 / City Admin | ❌ |
| `N-CAM1` (كاميرا) | Surveillance Center PC | ✅ |
| `N-CAM1` | أي حاجة تانية (مستشفى، سكني، إنترنت) | ❌ |

**الإثبات:** `show access-lists TRAFFIC-IN` على R-GOV و R-NORTH، و `show access-lists CCTV-IN`.

---

## Scenario 5 — Disaster Mode: Emergency Mesh (فكرة الريكورد ③)

**الهدف:** حريق/كارثة في مركز المدينة قطع الشبكة، والمستشفيات والطوارئ يفضلوا متصلين ببعض عن طريق الحلقة الاحتياطية.

**المرحلة A — المنطقة اتعزلت عن المركز:**
1. على R-NORTH: `shutdown` على `g0/1` و `g0/2` (الوصلتين للـ Core).
2. من `H1-PC1`: `tracert` لـ PC الإسعاف (`10.30.20.10x`).
3. **المتوقع:** المسار بقى `10.41.10.1` ← `172.16.3.1` (R-EMS عن طريق الـ Serial) ← الإسعاف. ✅
4. ومن `H1-PC1`: Browser ← `medrec.smartcity.gov` ← ✅ (عن طريق R-EMS ← Core ← DC).

**المرحلة B — مركز المدينة كله وقع:**
1. رجعوا R-NORTH `no shutdown`.
2. اطفوا **CORE1 و CORE2** (تاب Physical ← زرار Power).
3. من `H1-PC1`: `ping` لـ `H2-PC1` (South) و `H3-PC1` (East) و PC الإسعاف ← ✅ كلهم شغالين عن طريق الحلقة.
4. `show ip route ospf` على R-NORTH ← كل المسارات بقت عن طريق `Serial0/0/0` و `Serial0/0/1`.
5. **ملاحظة للتقرير:** الـ Data Center مش هيبقى متاح في المرحلة دي لأنه متوصل بالـ Core بس، والحل في الواقع إن يبقى فيه **Disaster Recovery site** تاني. الجنوب والشرق والطوارئ بيفضلوا يدوا IPs لأجهزتهم لأن الـ DHCP على الراوتر بتاعهم، أما الشمال فبيعتمد على السيرفر المركزي، فأجهزته بتكمل بالـ IP اللي معاها بس ومفيش أجهزة جديدة تقدر تاخد IP. قارنوا ده في التقرير.
6. شغلوا الـ Core تاني ← OSPF يرجع يستخدم المسار الأساسي لوحده (Cost أقل) ← `tracert` تاني يثبت.

---

## Scenario 6 — Network Guardian (فكرة الريكورد ②)

**6.A — محاولات دخول متكررة (Brute Force):**
1. من `NOC-PC`: Command Prompt ← `ssh -l admin 10.41.99.1` ← اكتبوا Password غلط 3 مرات.
2. **المتوقع:** R-NORTH يدخل **Quiet mode** لمدة 120 ثانية ويرفض أي دخول (`login block-for 120 attempts 3 within 60`)، ورسالة `%SEC_LOGIN-1-QUIET_MODE_ON` تظهر على الـ Syslog.
3. بعد دقيقتين: `ssh -l admin 10.41.99.1` ← Password `Admin@2026` ← ✅ ← `show login`.

**6.B — جهاز مش مسموحله يعمل Management:**
- من `N-RES-PC1`: `ssh -l admin 10.41.50.1` ← ❌ Connection refused (الـ VTY مقفولة على الـ NOC بس بـ `access-class 10`).

**6.C — جهاز غريب اتوصل في المستشفى (Port Security):**
1. اتأكدوا إن `H1-PC1` عمل ping مرة (عشان السويتش يتعلم الـ MAC بتاعه sticky)، وعلى SW-NORTH: `show port-security address`.
2. شيلوا كابل `H1-PC1` من Fa0/1 ووصلوا مكانه Laptop جديد اسمه `ROGUE-LAPTOP` واعملوا منه ping.
3. **المتوقع:** البورت يبقى **أحمر** (err-disabled)، و `show port-security interface fa0/1` = `Secure-shutdown`، و Violation count = 1، ورسالة `%PORT_SECURITY-2-PSECURE_VIOLATION` على الـ Syslog.
4. الإرجاع: رجعوا `H1-PC1` ← على السويتش `interface fa0/1` ← `shutdown` ← `no shutdown`.

**6.D — لوحة المراقبة:** افتحوا سيرفر **SYSLOG** ← Services ← SYSLOG: كل الأحداث من السيناريوهات (Link down، OSPF، Login، Port security، ACL deny) متجمعة في مكان واحد بالوقت (من NTP). ده "الحارس" اللي بيبلغ المسؤول.
(اختياري: من NOC-PC ← Desktop ← **MIB Browser** ← Address `10.41.99.1` ← Community `CityGuardRO` ← Get، لقراءة حالة الراوتر بـ SNMP.)

> لو `login block-for` مش متاح في نسخة PT بتاعتكم، اعرضوا 6.B و 6.C و 6.D (كفاية لإثبات الفكرة).

---

## Scenario 7 — Wi-Fi Coverage Audit (فكرة الريكورد ①)

**الهدف:** نكتشف المناطق اللي الـ Wi-Fi فيها ضعيف/ميت في الحي ونحلها.

1. في الأول شغلوا **N-AP1 بس** (N-AP2 لسه مش متحط).
2. روحوا **Physical** view ← المدينة ← حطوا المنطقة الشمالية، والموبايلات حوالين N-AP1.
3. اسحبوا موبايل `N-PHONE2` بعيد عن الـ AP (طرف الحي).
4. **المتوقع:** الموبايل يفقد الاتصال (في Logical view الخط اللاسلكي بيختفي، و `ipconfig` مش بيجيب IP / الـ ping بيفشل). ← دي **Dead Zone**. سجلوها في جدول "Coverage Map" في التقرير (المكان + الحالة).
5. **الحل:** حطوا `N-AP2` قريب من المكان ده ووصلوه في SW-NORTH **Fa0/21** بنفس SSID `CITY-FREE-WIFI` ونفس الـ Password.
6. **المتوقع:** الموبايل يتصل بـ N-AP2 لوحده، ياخد IP من Pool `N-WIFI`، و `www.smartcity.gov` تفتح.
7. اعملوا Screenshot قبل وبعد (ده "خريطة التغطية" بتاعة المنطقة).

---

## Bonus (اختياري) — Smart Fire Alarm بالـ IoT

لو عايزين لمسة "Smart City" زيادة، Packet Tracer فيه أجهزة IoT:
1. سيرفر `IOT-SERVER` (10.10.100.15) ← Services ← **IoT** ← ON.
2. حطوا في منطقة سكنية **Smoke Detector** + **Fire Sprinkler** + **Siren**، ووصلوهم على SW-NORTH (VLAN 50)، وخلوهم DHCP، ومن Config ← **IoT Server** ← Remote Server = `10.10.100.15`.
3. من PC الإطفاء: Browser ← `iot.smartcity.gov` ← اعملوا حساب ← Conditions: **لو Smoke Detector اشتغل ← Sprinkler ON + Siren ON**.
4. ده بيربط فكرة "حريق في منطقة" بالشبكة بشكل عملي.

> الخطوات دي بتختلف شوية حسب نسخة PT، فاعتبروها إضافة بعد ما الأساسي يشتغل.

---

## Checklist قبل التسليم

- [ ] كل الـ PCs واخدة IP من DHCP
- [ ] `show ip ospf neighbor` على كل راوتر فيه الجيران المتوقعين
- [ ] Scenario 0 → 7 متصورين Screenshots
- [ ] جدول Addressing + Topology diagram في التقرير
- [ ] شرح المتطلبات الأربعة (Fault Tolerance / Scalability / QoS / Security) وإزاي المشروع حققها
- [ ] الملف `.pkt` محفوظ بآخر نسخة
