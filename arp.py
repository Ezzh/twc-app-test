#!/usr/bin/env python3
"""Tiny L2 recon helper: ARP sniff/probe over AF_PACKET."""
import socket
import struct
import sys
import time

ETH_P_ALL = 0x0003
ARP = 0x0806


def get_mac(ifname):
    with open("/sys/class/net/%s/address" % ifname) as f:
        return bytes.fromhex(f.read().strip().replace(":", ""))


def get_ip(ifname):
    out = []
    try:
        import fcntl
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        for i in range(1):
            req = struct.pack("256s", ifname.encode()[:15])
            res = fcntl.ioctl(s.fileno(), 0x8915, req)  # SIOCGIFADDR
            out.append(socket.inet_ntoa(res[20:24]))
    except Exception:
        pass
    return out


def arp_frame(op, sha, spa, tha, tpa):
    eth = b"\xff" * 6 + sha + struct.pack("!H", ARP)
    a = struct.pack("!HHBBH", 1, 0x0800, 6, 4, op)
    a += sha + socket.inet_aton(spa) + tha + socket.inet_aton(tpa)
    return eth + a


def parse_arp(data):
    if len(data) < 42:
        return None
    et = struct.unpack("!H", data[12:14])[0]
    if et != ARP:
        return None
    htype, ptype, hlen, plen, op = struct.unpack("!HHBBH", data[14:22])
    sha = data[22:28]
    spa = socket.inet_ntoa(data[28:32])
    tha = data[32:38]
    tpa = socket.inet_ntoa(data[38:42])
    mac = lambda b: ":".join("%02x" % x for x in b)
    return op, mac(sha), spa, mac(tha), tpa


def open_sock(ifname):
    s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(ETH_P_ALL))
    s.bind((ifname, 0))
    return s


def cmd_sniff(ifname, seconds):
    s = open_sock(ifname)
    s.settimeout(0.5)
    end = time.time() + float(seconds)
    seen = {}
    while time.time() < end:
        try:
            data, _ = s.recvfrom(65535)
        except socket.timeout:
            continue
        r = parse_arp(data)
        if r:
            op, sha, spa, tha, tpa = r
            print("ARP op=%d %s(%s) -> %s(%s)" % (op, spa, sha, tpa, tha), flush=True)
        else:
            if len(data) >= 14:
                et = struct.unpack("!H", data[12:14])[0]
                dst = ":".join("%02x" % x for x in data[0:6])
                src = ":".join("%02x" % x for x in data[6:12])
                key = (et, src)
                if key not in seen:
                    seen[key] = time.time()
                    print("ETH type=0x%04x %s -> %s len=%d" % (et, src, dst, len(data)), flush=True)


def cmd_arp(ifname, ips):
    mac = get_mac(ifname)
    ip = (get_ip(ifname) or ["0.0.0.0"])[0]
    s = open_sock(ifname)
    s.settimeout(1.0)
    for ip_target in ips:
        frame = arp_frame(1, mac, ip, b"\x00" * 6, ip_target)
        s.send(frame)
        deadline = time.time() + 1.5
        while time.time() < deadline:
            try:
                data = s.recv(65535)[0]
            except socket.timeout:
                break
            r = parse_arp(data)
            if r and r[0] == 2 and r[2] == ip_target:
                print("%s is-at %s" % (ip_target, r[1]), flush=True)
                break
        else:
            print("%s no-reply" % ip_target, flush=True)


def main():
    if len(sys.argv) < 3:
        print("usage: arp.py sniff <iface> <sec> | arp.py probe <iface> <ip> [ip...]")
        return
    cmd = sys.argv[1]
    ifname = sys.argv[2]
    if cmd == "sniff":
        cmd_sniff(ifname, sys.argv[3] if len(sys.argv) > 3 else 10)
    elif cmd == "probe":
        cmd_arp(ifname, sys.argv[3:])


if __name__ == "__main__":
    main()
