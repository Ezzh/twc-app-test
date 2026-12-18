import socket
import struct
import random
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def tcp(ip, port, timeout=1.2):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        return s.connect_ex((ip, port))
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
        data, _ = s.recvfrom(512)
        return "OK len=%d" % len(data)
    except Exception as e:
        return "ERR %r" % (e,)
    finally:
        s.close()


def probe():
    time.sleep(2)
    out = ["P4 PROBE START"]
    out.append("ROUTE: " + open("/proc/net/route").read().replace("\n", " | "))
    out.append("MAC: " + open("/sys/class/net/eth0/address").read().strip())
    out.append("DNS 85.193.93.193 -> " + dnsq("85.193.93.193"))
    out.append("DNS 1.1.1.1 -> " + dnsq("1.1.1.1"))
    for ip, p in [("1.1.1.1", 443), ("80.90.188.1", 443), ("10.0.0.1", 443),
                  ("85.193.93.193", 53), ("92.53.116.111", 443), ("89.23.100.119", 443),
                  ("92.63.177.4", 443), ("89.111.180.243", 443)]:
        out.append("TCP %s:%s -> %s" % (ip, p, tcp(ip, p)))
    out.append("ARP: " + open("/proc/net/arp").read().replace("\n", " | "))
    out.append("P4 PROBE END")
    print("\n".join(out), flush=True)


class H(BaseHTTPRequestHandler):
    def do_GET(self):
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
