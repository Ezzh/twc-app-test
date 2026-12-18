import json
import random
import socket
import struct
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


def report():
    rep = {}
    try:
        rep["macs"] = {n: open("/sys/class/net/%s/address" % n).read().strip()
                       for n in ("eth0", "eth1") if __import__("os").path.exists("/sys/class/net/%s/address" % n)}
        rep["route"] = open("/proc/net/route").read().strip()
        rep["dns"] = dnsq("85.193.93.193")
        rep["tcp"] = ["%s:%s=%s" % (ip, p, tcp(ip, p)) for ip, p in
                      [("1.1.1.1", 443), ("8.8.8.8", 53), ("80.90.188.1", 443),
                       ("10.0.0.1", 443), ("192.168.4.181", 8000), ("85.193.93.193", 53)]]
        rep["arp"] = open("/proc/net/arp").read().strip()
    except Exception as e:
        rep["err"] = repr(e)
    return rep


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
    time.sleep(2)
    for i in range(5):
        print("IPV REPORT " + json.dumps(report()), flush=True)
        time.sleep(4)
    ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
