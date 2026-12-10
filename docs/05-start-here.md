# ابدأ من هنا: أول خطوات المشروع

الفكرة: مانبنيش المدينة كلها مرة واحدة. نبني **جزء صغير شغال من أوله لآخره** (Milestone 1)، نتأكد إنه تمام، وبعدين نكبّر.

---

## الخطوة 0: تجهيز (كل الفريق، النهارده، ربع ساعة)

1. **Packet Tracer:** كلكم تنزلوا **نفس النسخة** (8.2.2 أو أحدث) من [netacad.com](https://www.netacad.com) (Resources ← Packet Tracer). اكتبوا رقم النسخة في الجروب، ولو حد عنده نسخة مختلفة يغيرها قبل ما يبدأ.
2. **الملفات:** من GitHub افتحوا الريبو ← اختاروا branch `claude/beautiful-knuth-jh9g8d` ← **Code ← Download ZIP**. أهم فولدر هو `configs/`.
3. **Drive مشترك** فيه الفولدرات دي:
   ```
   01-PKT-Master/      ← الملف الرئيسي (A1 بس اللي يرفع فيه)
   02-PKT-Practice/    ← ملفات كل واحد التجريبية
   03-Screenshots/     ← فولدر لكل سيناريو
   04-Report-Parts/    ← كل واحد يرفع جزءه Word
   05-Challenges.docx  ← المشاكل وحلولها
   ```
4. **الأسماء:** حددوا مين A1 لحد C2 (حسب `Team-Plan.pdf`)، وابعتوا الأسماء عشان نحدّث الـ PDF.

---

## الخطوة 1: Milestone 1 (A1، والفريق يتفرج أو يعمل نفس الحاجة في ملف تجريبي)

**الهدف:** PC في حي الشمال ياخد IP من سيرفر الـ DHCP في الـ Data Center، ويفتح موقع المدينة.
**الوقت المتوقع:** ساعة ونص لساعتين.

### 1.1 حطوا الأجهزة دي بس

| الجهاز | الموديل |
|---|---|
| CORE1, CORE2 | 3560-24PS |
| R-DC | 2911 |
| R-NORTH | 2911 + **HWIC-2T** (اطفوا الراوتر ← ركبوا الموديول ← شغلوه) |
| SW-DC, SW-NORTH | 2960-24TT |
| DNS, DHCP, WEB | Server-PT |
| N-RES-PC1, H1-PC1 | PC-PT |

### 1.2 التوصيل

| من | إلى | الكابل |
|---|---|---|
| CORE1 G0/1 | CORE2 G0/1 | Cross-Over |
| R-DC G0/1 | CORE1 Fa0/1 | Straight |
| R-DC G0/2 | CORE2 Fa0/1 | Straight |
| R-NORTH G0/1 | CORE1 Fa0/4 | Straight |
| R-NORTH G0/2 | CORE2 Fa0/4 | Straight |
| R-DC G0/0 | SW-DC G0/1 | Straight |
| R-NORTH G0/0 | SW-NORTH G0/1 | Straight |
| DNS / DHCP / WEB | SW-DC Fa0/1 / Fa0/2 / Fa0/3 | Straight |
| H1-PC1 | SW-NORTH Fa0/1 | Straight |
| N-RES-PC1 | SW-NORTH Fa0/11 | Straight |

### 1.3 الكونفيج (الصقوه من فولدر `configs/`)

بالترتيب: `CORE1.txt` ← `CORE2.txt` ← `R-DC.txt` ← `R-NORTH.txt` ← `SW-DC.txt` ← `SW-NORTH.txt`

- الصقوا **block ورا block** مش الملف كله مرة واحدة.
- في الـ Milestone ده هتلاقوا Serial interfaces في R-NORTH لسه Down، ودي حاجة طبيعية لأن الراوترات التانية لسه ماتحطتش.
- أمر `crypto key generate rsa` بياخد ثانيتين، فاستنوا لحد ما يخلص قبل ما تلصقوا اللي بعده.

### 1.4 السيرفرات

| السيرفر | IP | Gateway | DNS |
|---|---|---|---|
| DNS | 10.10.100.10 /24 | 10.10.100.1 | 10.10.100.10 |
| DHCP | 10.10.100.11 /24 | 10.10.100.1 | 10.10.100.10 |
| WEB | 10.10.100.12 /24 | 10.10.100.1 | 10.10.100.10 |

- **DNS** ← Services ← DNS ← ON ← ضيفوا: `www.smartcity.gov` = `10.10.100.12`
- **DHCP** ← Services ← DHCP ← ON ← ضيفوا 2 pools بس دلوقتي:

  | Pool | Gateway | DNS | Start IP | Mask | Max |
  |---|---|---|---|---|---|
  | N-HOSPITAL1 | 10.41.10.1 | 10.10.100.10 | 10.41.10.100 | 255.255.255.0 | 100 |
  | N-RESIDENTIAL | 10.41.50.1 | 10.10.100.10 | 10.41.50.100 | 255.255.255.0 | 100 |

- **WEB** ← Services ← HTTP ← سيبوه ON (عدلوا الصفحة بعدين).
- على DNS و DHCP اقفلوا HTTP.

### 1.5 الاختبار

| # | فين | الأمر | المتوقع |
|---|---|---|---|
| 1 | CORE1 | `show ip ospf neighbor` | CORE2 و R-DC و R-NORTH (حالة FULL) |
| 2 | R-NORTH | `show ip route ospf` | شبكة `10.10.100.0` جاية من CORE1 و CORE2 |
| 3 | SW-NORTH | `show vlan brief` | Fa0/1 في VLAN 10 و Fa0/11 في VLAN 50 |
| 4 | N-RES-PC1 | IP Configuration ← DHCP | IP زي `10.41.50.100` |
| 5 | H1-PC1 | IP Configuration ← DHCP | IP زي `10.41.10.100` |
| 6 | N-RES-PC1 | `ping www.smartcity.gov` | Reply من `10.10.100.12` |
| 7 | N-RES-PC1 | Web Browser ← `www.smartcity.gov` | صفحة السيرفر |
| 8 | N-RES-PC1 | `ping 10.41.10.100` (المستشفى) | ❌ ممنوع، ودي أول ACL شغالة (HOSP-PROTECT) |

**لو الـ 8 اختبارات نجحوا:** احفظوا الملف باسم `SmartCity_v1_A1.pkt` وارفعوه على `01-PKT-Master`. الأساس كده سليم، وكل اللي جاي تكرار لنفس الطريقة.

---

## لو حاجة مااشتغلتش

| المشكلة | الحل |
|---|---|
| اللمبة حمرا على الكابل | `show ip interface brief`، ولو الحالة `administratively down` اعملوا `no shutdown` |
| OSPF مفيش neighbors | اتأكدوا إن الكابل في البورت الصح حسب الجدول، واضغطوا Fast Forward Time كذا مرة |
| الـ PC مش بياخد IP | ① `show interfaces trunk` على السويتش ② `ip helper-address` موجود على الـ subinterface ③ الـ Pool في السيرفر الـ Gateway بتاعه صح ④ DHCP Service = ON |
| `% Invalid input` | الصقوا السطر ده لوحده تاني. لو كمل يرفض، ابعتولي السطر ورسالة الخطأ |
| أي حاجة تانية | اعملوا Screenshot للأمر والنتيجة وابعتوه |

---

## الخطوة 2: بعد الـ Milestone 1 (باقي الأسبوع الأول بالتوازي)

| مين | يعمل إيه |
|---|---|
| A2 | يضيف R-GOV و SW-GOV على نفس الطريقة في ملف تجريبي |
| A3 | R-EMS + SW-EMS + يجرب وصلة Serial بين R-EMS و R-NORTH |
| A4 | يكمل حي الشمال: الكاميرا والإشارة والـ APs |
| A5 | يعمل الجنوب والشرق (نسخة من الشمال) |
| B1 | يكمل باقي pools الشمال (3) وسيرفر الإيميل والـ MEDREC |
| B2 | يجرب ACL وSSH وPort Security على Milestone 1 |
| B3 | يجرب AP وموبايل على VLAN 60 |
| C1, C2 | Template التقرير + الفصل 1 و2 + رسمة الـ Topology |

بعدها **جلسة التجميع** في الأسبوع التاني (راجعوا `Team-Plan.pdf`).
