#!/usr/bin/env python3
"""Generate copy-paste CLI configs for every Cisco device in the Smart City project.

Run:  python3 tools/generate_configs.py
Output goes to configs/<DEVICE>.txt
Change the plan here (VLANs, IPs, ACLs) and regenerate instead of editing by hand.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "configs"

DHCP_SERVER = "10.10.100.11"
DNS_SERVER = "10.10.100.10"
WEB_SERVER = "10.10.100.12"
MAIL_SERVER = "10.10.100.13"
SYSLOG_NTP = "10.10.100.14"
NOC_NET = ("10.10.110.0", "0.0.0.255")

RELAY_SITES = {"R-NORTH"}  # sites served by the central DHCP server through ip helper-address
POOL_PREFIX = {"R-DC": "DC", "R-GOV": "GOV", "R-EMS": "EMS", "R-SOUTH": "S", "R-EAST": "E"}

ENABLE_SECRET = "City@2026"
CONSOLE_PASS = "cisco"
ADMIN_USER, ADMIN_PASS = "admin", "Admin@2026"

# ---------------------------------------------------------------- ACLs
ACLS = {
    # Public Wi-Fi: DHCP + DNS + city portal + e-mail (report emergencies) + Internet only
    "WIFI-IN": """ip access-list extended WIFI-IN
 remark --- Public Wi-Fi: Internet + public services only ---
 permit udp any any eq bootps
 permit udp any host {dns} eq domain
 permit tcp any host {web} eq www
 permit tcp any host {mail} eq smtp
 permit tcp any host {mail} eq pop3
 deny ip any 10.0.0.0 0.255.255.255 log
 deny ip any 172.16.0.0 0.0.255.255 log
 permit ip any any""",
    # Traffic network: talks only to other traffic networks + a few public services
    "TRAFFIC-IN": """ip access-list extended TRAFFIC-IN
 remark --- Traffic network isolation ---
 permit udp any any eq bootps
 permit ip any 10.20.30.0 0.0.0.255
 permit ip any 10.41.30.0 0.0.0.255
 permit ip any 10.42.30.0 0.0.0.255
 permit ip any 10.43.30.0 0.0.0.255
 permit ip any 10.10.110.0 0.0.0.255
 permit udp any host {dns} eq domain
 permit tcp any host {web} eq www
 permit tcp any host {mail} eq smtp
 permit tcp any host {mail} eq pop3
 deny ip any any log""",
    # CCTV cameras: only to the Surveillance Center
    "CCTV-IN": """ip access-list extended CCTV-IN
 remark --- Cameras talk only to the Surveillance Center ---
 permit udp any any eq bootps
 permit ip any 10.20.40.0 0.0.0.255
 permit ip any 10.10.110.0 0.0.0.255
 permit udp any host {dns} eq domain
 deny ip any any log""",
    # Hospitals accept traffic only from hospitals, emergency services and the data center
    "HOSP-PROTECT": """ip access-list standard HOSP-PROTECT
 remark --- Who may reach a hospital LAN ---
 permit 10.41.10.0 0.0.0.255
 permit 10.42.10.0 0.0.0.255
 permit 10.43.10.0 0.0.0.255
 permit 10.30.0.0 0.0.255.255
 permit 10.10.0.0 0.0.255.255
 deny any log""",
    # Medical records server: hospitals, ambulance center, ambulance units, NOC
    "MEDDATA-PROTECT": """ip access-list standard MEDDATA-PROTECT
 remark --- Who may reach the medical records server ---
 permit 10.41.10.0 0.0.0.255
 permit 10.42.10.0 0.0.0.255
 permit 10.43.10.0 0.0.0.255
 permit 10.30.20.0 0.0.0.255
 permit 10.30.23.0 0.0.0.255
 permit 10.10.110.0 0.0.0.255
 deny any log""",
}


def acl_text(name):
    return ACLS[name].format(dns=DNS_SERVER, web=WEB_SERVER, mail=MAIL_SERVER)


# ---------------------------------------------------------------- sites
# vlan: (id, name, acl_in, acl_out, dhcp)
DISTRICT_VLANS = [
    (10, "HOSPITAL", None, "HOSP-PROTECT", True),
    (30, "TRAFFIC-SIGNALS", "TRAFFIC-IN", None, True),
    (40, "CCTV-CAMERAS", "CCTV-IN", None, True),
    (50, "RESIDENTIAL", None, None, True),
    (60, "PUBLIC-WIFI", "WIFI-IN", None, True),
    (99, "MANAGEMENT", None, None, False),
]

SITES = {
    "R-DC": dict(z=10, n=0, rid="4.4.4.4", desc="Data Center", vlans=[
        (100, "SERVERS", None, None, False),
        (101, "MEDICAL-DATA", None, "MEDDATA-PROTECT", False),
        (110, "NOC-GUARDIAN", None, None, True),
        (99, "MANAGEMENT", None, None, False)]),
    "R-GOV": dict(z=20, n=1, rid="5.5.5.5", desc="City Administration / Traffic / Surveillance", vlans=[
        (70, "CITY-ADMIN", None, None, True),
        (30, "TRAFFIC-CONTROL-CENTER", "TRAFFIC-IN", None, True),
        (40, "SURVEILLANCE-CENTER", None, None, True),
        (99, "MANAGEMENT", None, None, False)]),
    "R-EMS": dict(z=30, n=2, rid="6.6.6.6", desc="Emergency Services", vlans=[
        (20, "AMBULANCE-CENTER", None, None, True),
        (21, "CIVIL-DEFENSE-FIRE", None, None, True),
        (22, "POLICE", None, None, True),
        (23, "AMBULANCE-UNITS-WLAN", None, None, True),
        (99, "MANAGEMENT", None, None, False)]),
    "R-NORTH": dict(z=41, n=3, rid="7.7.7.7", desc="North District + Hospital 1", vlans=DISTRICT_VLANS),
    "R-SOUTH": dict(z=42, n=4, rid="8.8.8.8", desc="South District + Hospital 2", vlans=DISTRICT_VLANS),
    "R-EAST": dict(z=43, n=5, rid="9.9.9.9", desc="East District + Hospital 3", vlans=DISTRICT_VLANS),
}

# Emergency mesh ring (serial, HWIC-2T in slot 0). (routerA, ifA, routerB, ifB, network)
# routerA is the DCE end (put the clock rate there).
MESH = [
    ("R-EMS", "s0/0/0", "R-NORTH", "s0/0/0", "172.16.3.0"),
    ("R-NORTH", "s0/0/1", "R-EAST", "s0/0/0", "172.16.3.4"),
    ("R-EAST", "s0/0/1", "R-SOUTH", "s0/0/0", "172.16.3.8"),
    ("R-SOUTH", "s0/0/1", "R-EMS", "s0/0/1", "172.16.3.12"),
]

# Core port for each router (same port number on CORE1 and CORE2)
CORE_PORT = {"R-DC": "fa0/1", "R-GOV": "fa0/2", "R-EMS": "fa0/3", "R-NORTH": "fa0/4",
             "R-SOUTH": "fa0/5", "R-EAST": "fa0/6", "R-EDGE": "fa0/7"}
CORE_N = {"R-DC": 0, "R-GOV": 1, "R-EMS": 2, "R-NORTH": 3, "R-SOUTH": 4, "R-EAST": 5, "R-EDGE": 6}


def ip_add(net, k):
    a, b, c, d = map(int, net.split("."))
    return f"{a}.{b}.{c}.{d + k}"


def p2p(core, name):
    """(core side ip, router side ip) on the /30 to CORE1 (core=1) or CORE2 (core=2)."""
    base = f"172.16.{core}.{4 * CORE_N[name]}"
    return ip_add(base, 1), ip_add(base, 2)


def common(hostname, is_switch=False):
    return f"""enable
configure terminal
hostname {hostname}
no ip domain-lookup
enable secret {ENABLE_SECRET}
service password-encryption
banner motd #Smart City Network - Authorized Access Only. All activity is logged.#
username {ADMIN_USER} secret {ADMIN_PASS}
ip domain-name smartcity.gov
crypto key generate rsa general-keys modulus 1024
ip ssh version 2
login block-for 120 attempts 3 within 60
access-list 10 remark --- Only the NOC (Network Guardian) may manage devices ---
access-list 10 permit {NOC_NET[0]} {NOC_NET[1]}
line console 0
 password {CONSOLE_PASS}
 login
 logging synchronous
 exit
line vty 0 15
 access-class 10 in
 transport input ssh
 login local
 exit
service timestamps log datetime msec
logging host {SYSLOG_NTP}
logging trap informational
ntp server {SYSLOG_NTP}
snmp-server community CityGuardRO RO
"""


def ospf_block(rid, networks, extra="", active=()):
    s = f"router ospf 1\n router-id {rid}\n"
    if active:
        s += " passive-interface default\n"
        for i in active:
            s += f" no passive-interface {i}\n"
    for n in networks:
        s += f" network {n} area 0\n"
    s += extra
    s += " exit\n"
    return s


def gen_site_router(name, site):
    z = site["z"]
    lines = [common(name)]
    used_acls = []
    for v in site["vlans"]:
        for a in (v[2], v[3]):
            if a and a not in used_acls:
                used_acls.append(a)
    for a in used_acls:
        lines.append("!\n" + acl_text(a) + "\n exit\n")

    # DHCP: North uses the central DHCP server (relay, as in the DHCP lab);
    # every other site runs its own DHCP pools on the router (survives core failure).
    if name not in RELAY_SITES:
        d = "!\n"
        for vid, vname, _, _, dhcp in site["vlans"]:
            if dhcp:
                d += f"ip dhcp excluded-address 10.{z}.{vid}.1 10.{z}.{vid}.99\n"
        for vid, vname, _, _, dhcp in site["vlans"]:
            if dhcp:
                d += (f"ip dhcp pool {POOL_PREFIX[name]}-{vname}\n network 10.{z}.{vid}.0 255.255.255.0\n"
                      f" default-router 10.{z}.{vid}.1\n dns-server {DNS_SERVER}\n exit\n")
        lines.append(d)
    lines.append(f"!\ninterface g0/0\n description Trunk to SW-{name[2:]}\n no shutdown\n exit\n")
    for vid, vname, acl_in, acl_out, dhcp in site["vlans"]:
        s = f"interface g0/0.{vid}\n description VLAN {vid} {vname}\n"
        s += f" encapsulation dot1Q {vid}{' native' if vid == 99 else ''}\n"
        s += f" ip address 10.{z}.{vid}.1 255.255.255.0\n"
        if dhcp and name in RELAY_SITES:
            s += f" ip helper-address {DHCP_SERVER}\n"
        if acl_in:
            s += f" ip access-group {acl_in} in\n"
        if acl_out:
            s += f" ip access-group {acl_out} out\n"
        s += " exit\n"
        lines.append(s)

    for core, ifc in ((1, "g0/1"), (2, "g0/2")):
        _, mine = p2p(core, name)
        lines.append(f"interface {ifc}\n description Uplink to CORE{core} {CORE_PORT[name]}\n"
                     f" ip address {mine} 255.255.255.252\n no shutdown\n exit\n")

    active = ["g0/1", "g0/2"]
    for a, ia, b, ib, net in MESH:
        for me, mif, peer, k in ((a, ia, b, 1), (b, ib, a, 2)):
            if me == name:
                s = (f"interface {mif}\n description EMERGENCY-MESH to {peer}\n"
                     f" ip address {ip_add(net, k)} 255.255.255.252\n")
                if k == 1:
                    s += " clock rate 128000\n"
                s += " no shutdown\n exit\n"
                lines.append(s)
                active.append(mif)

    lines.append(ospf_block(site["rid"], ["10.0.0.0 0.255.255.255", "172.16.0.0 0.0.255.255"],
                            active=active))
    lines.append("end\nwrite memory\n")
    return "\n".join(lines)


def gen_core(num):
    name = f"CORE{num}"
    other = 2 if num == 1 else 1
    s = common(name, is_switch=True)
    s += "!\nip routing\n"
    s += (f"interface g0/1\n description Core interconnect to CORE{other}\n no switchport\n"
          f" ip address 172.16.0.{num} 255.255.255.252\n no shutdown\n exit\n")
    for r, port in CORE_PORT.items():
        mine, _ = p2p(num, r)
        s += (f"interface {port}\n description Link to {r}\n no switchport\n"
              f" ip address {mine} 255.255.255.252\n no shutdown\n exit\n")
    s += "interface range fa0/8 - 24 , g0/2\n shutdown\n exit\n"
    s += ospf_block(f"{num}.{num}.{num}.{num}", ["172.16.0.0 0.0.255.255"])
    s += "end\nwrite memory\n"
    return s


def gen_edge():
    name = "R-EDGE"
    s = common(name)
    for core, ifc in ((1, "g0/0"), (2, "g0/1")):
        _, mine = p2p(core, name)
        s += (f"interface {ifc}\n description Link to CORE{core}\n ip address {mine} 255.255.255.252\n"
              f" ip nat inside\n no shutdown\n exit\n")
    s += ("interface g0/2\n description Internet (ISP)\n ip address 203.0.113.1 255.255.255.252\n"
          " ip nat outside\n no shutdown\n exit\n")
    s += ("access-list 1 remark --- Private city networks allowed to the Internet (PAT) ---\n"
          "access-list 1 permit 10.0.0.0 0.255.255.255\n"
          "ip nat inside source list 1 interface g0/2 overload\n"
          f"ip nat inside source static {WEB_SERVER} 203.0.113.10\n"
          "ip route 0.0.0.0 0.0.0.0 203.0.113.2\n")
    s += ospf_block("3.3.3.3", ["172.16.0.0 0.0.255.255"], extra=" default-information originate\n")
    s += "end\nwrite memory\n"
    return s


def gen_isp():
    return """enable
configure terminal
hostname R-ISP
no ip domain-lookup
enable secret isp
interface g0/0
 description To Smart City R-EDGE
 ip address 203.0.113.2 255.255.255.252
 no shutdown
 exit
interface g0/1
 description Internet servers LAN
 ip address 198.51.100.1 255.255.255.0
 no shutdown
 exit
! public block used by the city's static NAT (city portal = 203.0.113.10)
ip route 203.0.113.8 255.255.255.248 203.0.113.1
end
write memory
"""


# switch port plans: list of (vlan, range, port_security)
SW_PORTS = {
    "district": [(10, "fa0/1 - 4", True), (30, "fa0/5 - 7", False), (40, "fa0/8 - 10", False),
                 (50, "fa0/11 - 15", False), (60, "fa0/20 - 21", False)],
    "R-GOV": [(70, "fa0/1 - 5", False), (30, "fa0/6 - 10", False), (40, "fa0/11 - 15", False)],
    "R-EMS": [(20, "fa0/1 - 5", False), (21, "fa0/6 - 10", False), (22, "fa0/11 - 15", False),
              (23, "fa0/20 - 21", False)],
    "R-DC": [(100, "fa0/1 - 10", False), (101, "fa0/11 - 12", True), (110, "fa0/13 - 15", True)],
}
SW_UNUSED = {
    "district": "fa0/16 - 19 , fa0/22 - 24 , g0/2",
    "R-GOV": "fa0/16 - 24 , g0/2",
    "R-EMS": "fa0/16 - 19 , fa0/22 - 24 , g0/2",
    "R-DC": "fa0/16 - 24 , g0/2",
}


def gen_switch(rname):
    site = SITES[rname]
    z = site["z"]
    key = rname if rname in SW_PORTS else "district"
    swname = "SW-" + rname[2:]
    s = common(swname, is_switch=True)
    for vid, vname, *_ in site["vlans"]:
        s += f"vlan {vid}\n name {vname}\n exit\n"
    s += "vlan 999\n name UNUSED-BLACKHOLE\n exit\n"
    allowed = ",".join(str(v[0]) for v in site["vlans"])
    s += (f"interface g0/1\n description Trunk to {rname} g0/0\n switchport mode trunk\n"
          f" switchport trunk native vlan 99\n switchport trunk allowed vlan {allowed}\n exit\n")
    for vid, rng, psec in SW_PORTS[key]:
        s += (f"interface range {rng}\n switchport mode access\n switchport access vlan {vid}\n"
              f" spanning-tree portfast\n")
        if psec:
            s += (" switchport port-security\n switchport port-security maximum 1\n"
                  " switchport port-security mac-address sticky\n"
                  " switchport port-security violation shutdown\n")
        s += " no shutdown\n exit\n"
    s += (f"interface range {SW_UNUSED[key]}\n switchport mode access\n switchport access vlan 999\n"
          " shutdown\n exit\n")
    s += (f"interface vlan 99\n ip address 10.{z}.99.2 255.255.255.0\n no shutdown\n exit\n"
          f"ip default-gateway 10.{z}.99.1\n")
    s += "end\nwrite memory\n"
    return s


def main():
    OUT.mkdir(exist_ok=True)
    files = {}
    for name, site in SITES.items():
        files[name] = gen_site_router(name, site)
        files["SW-" + name[2:]] = gen_switch(name)
    files["CORE1"] = gen_core(1)
    files["CORE2"] = gen_core(2)
    files["R-EDGE"] = gen_edge()
    files["R-ISP"] = gen_isp()
    for k, v in files.items():
        (OUT / f"{k}.txt").write_text(v)
        print("wrote", OUT / f"{k}.txt")


if __name__ == "__main__":
    main()
