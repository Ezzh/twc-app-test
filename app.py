import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def tcp(ip, port, timeout=1.5):
    s = socket.socket()
    s.settimeout(timeout)
    try:
        return s.connect_ex((ip, port))
    except Exception as e:
        return "err:%r" % (e,)
    finally:
        s.close()


def probe():
    time.sleep(2)
    print("PROBE START", flush=True)
    try:
        print("ROUTE:", open("/proc/net/route").read().replace("\n", " | "), flush=True)
    except Exception as e:
        print("route err", e, flush=True)
    targets = [
        ("1.1.1.1", 443), ("8.8.8.8", 53),
        ("10.0.0.1", 443), ("10.0.0.1", 80), ("10.0.0.2", 443),
        ("10.10.0.1", 443), ("10.1.0.1", 443),
        ("192.168.4.181", 443), ("192.168.4.181", 8000),
        ("192.168.4.1", 443), ("192.168.4.72", 8000),
        ("192.168.1.1", 443), ("172.16.0.1", 443),
        ("172.17.0.1", 22), ("169.254.169.254", 80),
        ("80.90.188.1", 22), ("80.90.188.1", 80), ("80.90.188.1", 443),
    ]
    for ip, p in targets:
        print("TCP %s:%s -> %s" % (ip, p, tcp(ip, p)), flush=True)
    try:
        print("ARP:", open("/proc/net/arp").read().replace("\n", " | "), flush=True)
    except Exception as e:
        print("arp err", e, flush=True)
    print("PROBE END", flush=True)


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
