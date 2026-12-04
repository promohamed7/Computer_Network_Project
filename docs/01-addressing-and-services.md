# العناوين والسيرفرات — Addressing & Services

## 1) قاعدة العناوين

كل شبكة LAN شكلها: **`10.<Zone>.<VLAN>.0 /24`** ، والـ Gateway دايمًا **`.1`** (الـ subinterface على الراوتر).

| Zone | المكان | الراوتر |
|---|---|---|
| 10 | Data Center | R-DC |
| 20 | City Hall (Admin + Traffic Center + Surveillance) | R-GOV |
| 30 | Emergency Services | R-EMS |
| 41 | North District | R-NORTH |
| 42 | South District | R-SOUTH |
| 43 | East District | R-EAST |

| VLAN | الاسم | موجودة في |
|---|---|---|
| 10 | HOSPITAL | North / South / East |
| 20 | AMBULANCE-CENTER | EMS |
| 21 | CIVIL-DEFENSE-FIRE | EMS |
| 22 | POLICE | EMS |
| 23 | AMBULANCE-UNITS-WLAN | EMS |
| 30 | TRAFFIC (Control Center في GOV، Signals في المناطق) | GOV + Districts |
| 40 | CCTV (Surveillance Center في GOV، Cameras في المناطق) | GOV + Districts |
| 50 | RESIDENTIAL | Districts |
| 60 | PUBLIC-WIFI | Districts |
| 70 | CITY-ADMIN | GOV |
| 99 | MANAGEMENT (Native VLAN) | كل السويتشات |
| 100 | SERVERS | DC |
| 101 | MEDICAL-DATA | DC |
| 110 | NOC-GUARDIAN | DC |
| 999 | UNUSED-BLACKHOLE | كل السويتشات |

أمثلة: مستشفى 1 = `10.41.10.0/24` (GW `10.41.10.1`) · Public Wi-Fi الجنوب = `10.42.60.0/24` · الشرطة = `10.30.22.0/24`.
إدارة السويتش: `10.<Zone>.99.2` (مثال SW-NORTH = `10.41.99.2`).

## 2) الوصلات بين الراوترات (/30)

| الوصلة | الشبكة | الطرف الأول | الطرف التاني |
|---|---|---|---|
| CORE1 G0/1 ↔ CORE2 G0/1 | 172.16.0.0/30 | CORE1 .1 | CORE2 .2 |
| CORE1 Fa0/1 ↔ R-DC G0/1 | 172.16.1.0/30 | .1 | .2 |
| CORE1 Fa0/2 ↔ R-GOV G0/1 | 172.16.1.4/30 | .5 | .6 |
| CORE1 Fa0/3 ↔ R-EMS G0/1 | 172.16.1.8/30 | .9 | .10 |
| CORE1 Fa0/4 ↔ R-NORTH G0/1 | 172.16.1.12/30 | .13 | .14 |
| CORE1 Fa0/5 ↔ R-SOUTH G0/1 | 172.16.1.16/30 | .17 | .18 |
| CORE1 Fa0/6 ↔ R-EAST G0/1 | 172.16.1.20/30 | .21 | .22 |
| CORE1 Fa0/7 ↔ R-EDGE G0/0 | 172.16.1.24/30 | .25 | .26 |
| CORE2 Fa0/x ↔ نفس الراوتر G0/2 (أو R-EDGE G0/1) | **172.16.2.x/30** | نفس الترتيب بالظبط | |
| R-EMS S0/0/0 ↔ R-NORTH S0/0/0 | 172.16.3.0/30 | EMS .1 (DCE) | NORTH .2 |
| R-NORTH S0/0/1 ↔ R-EAST S0/0/0 | 172.16.3.4/30 | NORTH .5 (DCE) | EAST .6 |
| R-EAST S0/0/1 ↔ R-SOUTH S0/0/0 | 172.16.3.8/30 | EAST .9 (DCE) | SOUTH .10 |
| R-SOUTH S0/0/1 ↔ R-EMS S0/0/1 | 172.16.3.12/30 | SOUTH .13 (DCE) | EMS .14 |
| R-EDGE G0/2 ↔ R-ISP G0/0 | 203.0.113.0/30 | EDGE .1 | ISP .2 |
| R-ISP G0/1 ↔ Internet LAN | 198.51.100.0/24 | ISP .1 | |

OSPF Router-IDs: CORE1 1.1.1.1 · CORE2 2.2.2.2 · R-EDGE 3.3.3.3 · R-DC 4.4.4.4 · R-GOV 5.5.5.5 · R-EMS 6.6.6.6 · R-NORTH 7.7.7.7 · R-SOUTH 8.8.8.8 · R-EAST 9.9.9.9 (كلهم Area 0).

NAT على R-EDGE: كل الشبكات `10.0.0.0/8` بتطلع الإنترنت بـ **PAT** على `203.0.113.1`، و Web Server المدينة ليه **Static NAT** = `203.0.113.10`.

## 3) الأجهزة اللي ليها Static IP

| الجهاز | VLAN / مكان | IP | Mask | Gateway | DNS |
|---|---|---|---|---|---|
| DNS | DC VLAN 100 | 10.10.100.10 | 255.255.255.0 | 10.10.100.1 | 10.10.100.10 |
| DHCP | DC VLAN 100 | 10.10.100.11 | 255.255.255.0 | 10.10.100.1 | 10.10.100.10 |
| WEB (City Portal) | DC VLAN 100 | 10.10.100.12 | 255.255.255.0 | 10.10.100.1 | 10.10.100.10 |
| MAIL | DC VLAN 100 | 10.10.100.13 | 255.255.255.0 | 10.10.100.1 | 10.10.100.10 |
| SYSLOG-NTP (Guardian) | DC VLAN 100 | 10.10.100.14 | 255.255.255.0 | 10.10.100.1 | 10.10.100.10 |
| IOT-SERVER (اختياري، سيناريو الـ Bonus) | DC VLAN 100 | 10.10.100.15 | 255.255.255.0 | 10.10.100.1 | 10.10.100.10 |
| MEDREC (Medical Records) | DC VLAN 101 | 10.10.101.10 | 255.255.255.0 | 10.10.101.1 | 10.10.100.10 |
| NOC-PC | DC VLAN 110 | DHCP (أو 10.10.110.10) | 255.255.255.0 | 10.10.110.1 | 10.10.100.10 |
| INTERNET-WEB | Internet | 198.51.100.10 | 255.255.255.0 | 198.51.100.1 | — |
| INTERNET-PC | Internet | 198.51.100.20 | 255.255.255.0 | 198.51.100.1 | — |

باقي الأجهزة كلها **DHCP**.

> في كل سيرفر من تاب **Services** اقفلوا الخدمات اللي مش تبعه (مثلًا HTTP بيبقى ON في كل السيرفرات بشكل افتراضي).

## 4) DHCP Server (10.10.100.11) — Services ← DHCP ← ON

لكل Pool: **Default Gateway** = `.1` بتاع الشبكة · **DNS** = `10.10.100.10` · **Start IP** = `.100` · **Mask** = `255.255.255.0` · **Max Users** = `100` ← **Add**.

| Pool Name | Default Gateway | Start IP |
|---|---|---|
| serverPool (عدّلوه) | 10.10.100.1 | 10.10.100.200 (Max 10) |
| DC-NOC | 10.10.110.1 | 10.10.110.100 |
| GOV-ADMIN | 10.20.70.1 | 10.20.70.100 |
| GOV-TRAFFIC-CENTER | 10.20.30.1 | 10.20.30.100 |
| GOV-SURVEILLANCE | 10.20.40.1 | 10.20.40.100 |
| EMS-AMBULANCE | 10.30.20.1 | 10.30.20.100 |
| EMS-FIRE | 10.30.21.1 | 10.30.21.100 |
| EMS-POLICE | 10.30.22.1 | 10.30.22.100 |
| EMS-UNITS | 10.30.23.1 | 10.30.23.100 |
| N-HOSPITAL1 | 10.41.10.1 | 10.41.10.100 |
| N-TRAFFIC | 10.41.30.1 | 10.41.30.100 |
| N-CCTV | 10.41.40.1 | 10.41.40.100 |
| N-RESIDENTIAL | 10.41.50.1 | 10.41.50.100 |
| N-WIFI | 10.41.60.1 | 10.41.60.100 |
| S-HOSPITAL2 | 10.42.10.1 | 10.42.10.100 |
| S-TRAFFIC | 10.42.30.1 | 10.42.30.100 |
| S-CCTV | 10.42.40.1 | 10.42.40.100 |
| S-RESIDENTIAL | 10.42.50.1 | 10.42.50.100 |
| S-WIFI | 10.42.60.1 | 10.42.60.100 |
| E-HOSPITAL3 | 10.43.10.1 | 10.43.10.100 |
| E-TRAFFIC | 10.43.30.1 | 10.43.30.100 |
| E-CCTV | 10.43.40.1 | 10.43.40.100 |
| E-RESIDENTIAL | 10.43.50.1 | 10.43.50.100 |
| E-WIFI | 10.43.60.1 | 10.43.60.100 |

الراوتر بيوصل طلب الـ DHCP للسيرفر بـ `ip helper-address 10.10.100.11` (DHCP Relay زي Lab DHCP بالظبط)، والسيرفر بيختار الـ Pool على حسب الشبكة اللي الطلب جاي منها.

## 5) DNS Server (10.10.100.10) — Services ← DNS ← ON

| Name | Type | Address |
|---|---|---|
| www.smartcity.gov | A Record | 10.10.100.12 |
| mail.smartcity.gov | A Record | 10.10.100.13 |
| log.smartcity.gov | A Record | 10.10.100.14 |
| iot.smartcity.gov | A Record | 10.10.100.15 |
| medrec.smartcity.gov | A Record | 10.10.101.10 |
| www.internet.com | A Record | 198.51.100.10 |

## 6) Mail Server (10.10.100.13) — Services ← EMAIL

- SMTP و POP3 = ON · Domain Name = `smartcity.gov` ← Set
- المستخدمين (Password لكلهم `1234`):
  `ambulance` · `fire` · `police` · `hospital1` · `hospital2` · `hospital3` · `traffic` · `cctv` · `admin` · `noc` · `citizen1` · `citizen2`
- على كل PC هيستخدم الإيميل: **Desktop ← Email**:
  Your Name / Email Address = `ambulance@smartcity.gov` ، Incoming & Outgoing Mail Server = `mail.smartcity.gov` ، User Name = `ambulance` ، Password = `1234`.

| الإيميل | يتعمل على |
|---|---|
| ambulance | PC في VLAN 20 (Ambulance Center) |
| fire / police | PC في VLAN 21 / 22 |
| hospital1/2/3 | PC في مستشفى كل منطقة |
| traffic | PC في Traffic Control Center |
| cctv | PC في Surveillance Center |
| citizen1 | PC سكني في North |
| citizen2 | موبايل على Public Wi-Fi في North |
| noc | NOC-PC |

## 7) Web Servers — Services ← HTTP

- **WEB (10.10.100.12)**: عدّلوا `index.html` لصفحة "Smart City Portal" فيها أرقام الطوارئ ولينك لبلاغ عن حادث (`mailto:ambulance@smartcity.gov`).
- **MEDREC (10.10.101.10)**: صفحة "Medical Records — Authorized Staff Only".
- **INTERNET-WEB (198.51.100.10)**: صفحة "Welcome to the Internet".

مثال لـ index.html بتاع البوابة:
```html
<html><body style="font-family:Arial">
<h1>Smart City Portal</h1>
<p>Ambulance: 123 &nbsp;|&nbsp; Fire: 180 &nbsp;|&nbsp; Police: 122</p>
<p>Report an accident: ambulance@smartcity.gov</p>
</body></html>
```

## 8) Syslog + NTP (10.10.100.14) — Network Guardian

- **Services ← SYSLOG** ← ON (هنا هتظهر كل رسائل الأجهزة: لينك وقع، OSPF اتغير، محاولة دخول غلط، بورت اتقفل...).
- **Services ← NTP** ← ON (مع Authentication OFF) — عشان كل الـ Logs يبقى عليها نفس الوقت.
- الأجهزة متكونفجة بـ `logging host 10.10.100.14` و `ntp server 10.10.100.14` و `service timestamps log datetime msec`.

## 9) Wireless

| AP | مكان | SSID | Security | VLAN |
|---|---|---|---|---|
| N-AP1, N-AP2 | SW-NORTH Fa0/20, Fa0/21 | CITY-FREE-WIFI | WPA2-PSK `Welcome2City` | 60 |
| S-AP1, S-AP2 | SW-SOUTH Fa0/20, Fa0/21 | CITY-FREE-WIFI | WPA2-PSK `Welcome2City` | 60 |
| E-AP1, E-AP2 | SW-EAST Fa0/20, Fa0/21 | CITY-FREE-WIFI | WPA2-PSK `Welcome2City` | 60 |
| EMS-AP | SW-EMS Fa0/20 | EMS-UNITS | WPA2-PSK `Ems@Secure2026` | 23 |

> الـ AP التاني في كل منطقة (AP2) بنحطه في سيناريو الـ Coverage عشان نغطي المنطقة الميتة.
