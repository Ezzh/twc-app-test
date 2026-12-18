import random
import socket
import struct
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def tcp(ip, p, t=1.0):
    s = socket.socket()
    s.settimeout(t)
    try:
        return s.connect_ex((ip, p))
    except Exception as e:
        return "err:%r" % (e,)
    finally:
        s.close()


def main():
    time.sleep(2)
    print("NN3 ROUTE " + open("/proc/net/route").read().replace("\n", " | "), flush=True)
    print("NN3 DEV " + open("/proc/net/dev").read().replace("\n", " | ")[:400], flush=True)
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    for i in range(1, 255):
        ip = "176.57.218.%d" % i
        try:
            udp.sendto(b"x", (ip, 9))
        except Exception:
            pass
    time.sleep(2)
    print("NN3 ARP " + open("/proc/net/arp").read().replace("\n", " | "), flush=True)
    for ip, p in [("176.57.218.1", 22), ("176.57.218.1", 80), ("176.57.218.1", 443),
                  ("176.57.218.254", 443), ("1.1.1.1", 443)]:
        print("NN3 TCP %s:%s -> %s" % (ip, p, tcp(ip, p)), flush=True)
    print("NN3 END", flush=True)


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
    main()
    ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
