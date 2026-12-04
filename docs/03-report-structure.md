# هيكل التقرير — Project Report Structure

**العنوان المقترح:** *Smart City Resilient Network: Design and Simulation of a Fault-Tolerant, Secure City-Wide Network Using Cisco Packet Tracer*

**اللغة:** إنجليزي (المصطلحات كلها إنجليزي في المادة)، ولو الدكتور عايز عربي نفس الهيكل ينفع.
**الحجم المتوقع:** 30–45 صفحة + الملاحق.
**العمود الأخير** = مين مسؤول عن الجزء ده (الرموز في [04-team-plan.md](04-team-plan.md)): **A** = فريق البنية (5)، **B** = فريق الخدمات والأمان (3)، **C** = فريق التوثيق (2).

---

## الصفحات الأولى

| الجزء | المحتوى | المسؤول |
|---|---|---|
| Cover Page | اسم الجامعة/الكلية، اسم المادة CCS311، عنوان المشروع، أسماء الـ 10 وأرقامهم، اسم الدكتورة والمعيد، التاريخ | C1 |
| Abstract | نص صفحة واحدة (150–250 كلمة): المشكلة، اللي اتعمل، التقنيات، النتايج | C1 (آخر حاجة تتكتب) |
| Table of Contents / List of Figures / List of Tables | تتعمل أوتوماتيك من Word (References ← Table of Contents) | C1 |

---

## Chapter 1 — Introduction (2–3 صفحات) — C1

1.1 **Background**: يعني إيه Smart City، وليه الشبكة هي العمود الفقري بتاعها.
1.2 **Problem Statement**: خدمات المدينة الحيوية (مستشفيات، إسعاف، إطفاء، شرطة) لازم تفضل متصلة وقت الحوادث وانقطاع الشبكة، ولازم تكون محمية من الشبكات العامة.
1.3 **Objectives**:
- ربط كل خدمات المدينة في شبكة واحدة hierarchical.
- Fault tolerance بمسارات احتياطية (dual-homing + emergency mesh).
- عزل الشبكات وصلاحيات محددة لكل شبكة (VLANs + ACLs).
- مراقبة الشبكة واكتشاف المشاكل (Network Guardian).
- تغطية Wi-Fi عامة واكتشاف المناطق الميتة.
1.4 **Scope & Tools**: Cisco Packet Tracer 8.2، الأجهزة المستخدمة، اللي داخل في المشروع واللي برّاه.
1.5 **Report Organization**: فقرة صغيرة بتقول كل فصل فيه إيه.

---

## Chapter 2 — Theoretical Background (6–8 صفحات) — C2 + مدخلات من B

كل جزء يتكتب باختصار ويتربط بالمحاضرة (اكتبوا "As discussed in Lecture X").

| القسم | المحتوى | من المادة |
|---|---|---|
| 2.1 Network Components | End devices, intermediate devices, media | Lecture 1, 2 |
| 2.2 Network Topologies | Star, Mesh, Tree/Hierarchical، وليه اخترنا Hierarchical + Partial mesh | Lecture 2 |
| 2.3 Reliable Network Requirements | Fault Tolerance, Scalability, QoS, Security | Lecture 3 |
| 2.4 OSI & TCP/IP Models + Encapsulation | | Lecture 5, Section 4 |
| 2.5 Addressing | IP vs MAC, subnetting /24 و /30 | Lecture 6, Sheets |
| 2.6 Application Protocols | DNS, DHCP, HTTP, SMTP, POP3 + البورتات | Lecture 7 |
| 2.7 Transport Layer | TCP vs UDP (مين بيستخدم إيه في مشروعنا) | Lecture 9 |
| 2.8 VLANs & Inter-VLAN Routing | Router-on-a-Stick, trunking, native VLAN | VLAN Lab |
| 2.9 DHCP Relay | `ip helper-address` | Lab DHCP |
| 2.10 OSPF | Link-state، cost، اختيار المسار، convergence | خارج المحاضرات |
| 2.11 ACLs | Standard vs Extended، مكان التطبيق (قريب من المصدر/الهدف) | خارج المحاضرات |
| 2.12 NAT/PAT | Private vs Public، PAT و Static NAT | خارج المحاضرات |
| 2.13 Wireless LAN | SSID, WPA2-PSK, coverage | Lecture 6 (Wireless) |
| 2.14 Device Security & Monitoring | SSH, Port Security, Syslog, NTP, SNMP | Tut2 + خارج المحاضرات |

---

## Chapter 3 — Requirements Analysis (3–4 صفحات) — C1 + B2

3.1 **City Entities & Their Needs**: جدول لكل جهة (مستشفى، إسعاف، إطفاء، شرطة، مرور، CCTV، إدارة، Data Center، Wi-Fi، سكني) واحتياجاتها من الشبكة.
3.2 **Functional Requirements**: مثال: "Every hospital must reach the ambulance center and the medical records server."
3.3 **Non-Functional Requirements**: Availability، Security، Scalability، Manageability.
3.4 **Security Policy Matrix**: جدول "مين يكلم مين" (موجود في README قسم 6).
3.5 **Project Ideas & Innovation**: الفكرة الأصلية + أفكار الريكورد التلاتة (Coverage Audit، Network Guardian، Emergency Mesh).

---

## Chapter 4 — Network Design (8–10 صفحات) — A1 + C2 (الرسومات)

| القسم | المحتوى | المصدر |
|---|---|---|
| 4.1 Design Approach | Hierarchical: Core / Distribution / Access | README قسم 3 |
| 4.2 Logical Topology Diagram | رسمة draw.io نضيفة بالـ IPs والـ VLANs | C2 يرسم من README |
| 4.3 Physical Topology | Screenshot من Physical view للمدينة | A1 |
| 4.4 Device Inventory | جدول الأجهزة والموديلات والعدد | README قسم 4 |
| 4.5 Addressing Plan | قاعدة 10.Zone.VLAN.0/24، جدول الـ /30 links | docs/01 |
| 4.6 VLAN Design | جدول الـ VLANs + خريطة البورتات | docs/01 + README |
| 4.7 Routing Design | OSPF single area، Router IDs، passive interfaces، الـ cost | A1 |
| 4.8 Redundancy Design | Dual-homing لكل منطقة + Emergency Mesh Ring + اتنين Core | A3 |
| 4.9 Security Design | ACLs الخمسة وليه كل واحدة في المكان ده، VTY ACL، Port security | B2 |
| 4.10 Services Design | DHCP pools، DNS records، Mail، Web، Syslog/NTP | B1 |
| 4.11 Wireless Design | APs، SSIDs، الأمان، خطة التغطية | B3 |
| 4.12 QoS Design | أولويات الترافيك (نظري) | B2 |

---

## Chapter 5 — Implementation (6–8 صفحات) — A (كل واحد جزء منطقته) + B1

5.1 **Implementation Steps**: المراحل من README قسم 5 بشكل مختصر.
5.2 **Core & Edge Configuration**: أهم الأوامر (مش الكونفيج كله) + شرح — A1
5.3 **Data Center & City Hall** — A2
5.4 **Emergency Services & Emergency Mesh** — A3
5.5 **District Networks (North / South / East)** — A4, A5
5.6 **Servers Configuration**: Screenshots لكل سيرفر (DHCP pools، DNS، Email) — B1
5.7 **Wireless Configuration**: Screenshots للـ AP والموبايل — B3
5.8 **Security Configuration**: ACLs، SSH، Port security، Syslog — B2

> قاعدة: في الفصل ده حطوا **مقتطفات** من الكونفيج بس (5–15 سطر) مع شرح، والكونفيج الكامل يروح Appendix A.

---

## Chapter 6 — Testing & Scenarios (8–10 صفحات) — B3 (منسق) + B2 + A3

6.1 **Test Plan**: جدول (Test ID، الوصف، من، إلى، المتوقع، النتيجة Pass/Fail).
6.2 **Baseline Verification** (Scenario 0): show ip ospf neighbor، show ip route، ipconfig، NAT — A1
6.3 **Scenario 1 – Accident Emergency Coordination** — B1
6.4 **Scenario 2 – Link Failure & Failover** — A3
6.5 **Scenario 3 – Security Breach from Public Wi-Fi** — B2
6.6 **Scenario 4 – Traffic Network Isolation** — B2
6.7 **Scenario 5 – Disaster Mode (Emergency Mesh)** — A3
6.8 **Scenario 6 – Network Guardian** — B2
6.9 **Scenario 7 – Wi-Fi Coverage Audit** — B3
6.10 **Results Summary**: جدول بكل الاختبارات والنتيجة.

لكل سيناريو نفس الشكل:
**Objective → Setup → Steps → Expected Result → Actual Result (Screenshot) → Analysis**

---

## Chapter 7 — Discussion (2–3 صفحات) — C1 + A1

7.1 **How the project achieves the four requirements**: جدول (Requirement ← التقنية اللي حققته ← السيناريو اللي أثبته).
| Requirement | Achieved by | Proven in |
|---|---|---|
| Fault Tolerance | Dual Core, dual-homing, emergency mesh, OSPF | Scenario 2, 5 |
| Scalability | Hierarchical design, addressing scheme، أي منطقة جديدة = راوتر + سويتش + نفس القالب | Chapter 4 |
| QoS | Design priorities | Section 4.12 |
| Security | VLANs, ACLs, SSH, port security, WPA2, Guardian | Scenario 3, 4, 6 |

7.2 **Challenges Faced**: المشاكل اللي قابلتوكم وحليتوها (اكتبوها أول بأول في جروب الفريق).
7.3 **Limitations**: QoS في PT محدود، الـ Data Center نقطة فشل وقت انهيار الـ Core، المحاكاة مش بتمثل Wi-Fi الحقيقي بدقة.
7.4 **Future Work**: Disaster Recovery site، HSRP، IPv6، IDS/IPS، Wireless LAN Controller، IoT sensors على نطاق أوسع.

---

## Chapter 8 — Conclusion (صفحة) — C1

---

## References — C2

- محاضرات CCS311 (Dr. Esraa Ahmed El-Refaay) والسكاشن.
- Cisco Networking Academy — Introduction to Networks (ITN).
- Cisco Packet Tracer documentation.
- أي مراجع تانية اتستخدمت (OSPF، ACL، NAT).
استخدموا شكل واحد (IEEE أو APA).

---

## Appendices

| Appendix | المحتوى | المسؤول |
|---|---|---|
| A | الكونفيج الكامل لكل جهاز (من `configs/` أو `show running-config`) | A1 يجمع |
| B | جداول العناوين و DHCP pools و DNS كاملة | B1 |
| C | Test cases كاملة | B3 |
| D | Team Contributions (مين عمل إيه، من [04-team-plan.md](04-team-plan.md)) | C1 |

---

## قواعد التنسيق

- الخط: Times New Roman أو Calibri 12، العناوين 14–16 Bold، مسافة 1.15.
- كل Screenshot ليه **رقم وعنوان**: `Figure 6.3: WIFI-IN ACL blocking access to Hospital 1`.
- كل جدول ليه رقم وعنوان فوقه.
- الأوامر بخط Consolas أو Courier في box رمادي.
- الصور تكون مقصوصة على الجزء المهم (مش الشاشة كلها).
- كل عضو يسلم جزءه لـ C1 **Word منفصل بنفس الـ Template** عشان التجميع يبقى سهل.

---

## هيكل العرض (Presentation) — C2

عرض 15–20 دقيقة، **كل واحد من الـ 10 يتكلم** (حوالي دقيقة ونص لكل واحد):

| # | الشريحة | المتكلم |
|---|---|---|
| 1 | Title + Team | C2 |
| 2 | Problem & Objectives | C1 |
| 3 | City overview + الأفكار المميزة | C1 |
| 4 | Topology & Hierarchical design | A1 |
| 5 | Addressing & VLAN plan | A2 |
| 6 | Redundancy & Emergency Mesh | A3 |
| 7 | District networks | A4 |
| 8 | Routing (OSPF) & NAT | A5 |
| 9 | Services (DHCP, DNS, Mail, Web) | B1 |
| 10 | Security & Network Guardian | B2 |
| 11 | Wireless & Coverage Audit | B3 |
| 12–14 | **Live Demo**: Scenario 1 → 3 → 2/5 (أهم 3 سيناريوهات) | B3 يشغّل، A3 و B2 يشرحوا |
| 15 | How we achieved the 4 requirements | C1 |
| 16 | Limitations & Future work + Q&A | C2 |

> جهزوا **فيديو مسجل للديمو** كـ backup لو Packet Tracer هنج وقت العرض.
