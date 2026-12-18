import socket
import struct
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def gw_probe(ttl):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.IPPROTO_IP, socket.IP_RECVERR, 1)
    s.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, ttl)
    s.settimeout(2)
    out = []
    try:
        s.sendto(b"x", ("1.1.1.1", 443))
        try:
            data, ancdata, flags, addr = s.recvmsg(1024, 2048, socket.MSG_ERRQUEUE)
            for lvl, typ, cd in ancdata:
                out.append("cmsg lvl=%d typ=%d len=%d hex=%s" % (lvl, typ, len(cd), cd.hex()[:200]))
                if lvl == socket.IPPROTO_IP and typ == 11 and len(cd) >= 16 + 8:
                    off = cd[16:16 + 16]
                    fam = struct.unpack("<H", off[0:2])[0]
                    ip = socket.inet_ntoa(off[4:8])
                    out.append("OFFENDER ttl=%d fam=%d ip=%s" % (ttl, fam, ip))
        except Exception as e:
            out.append("recverr %r" % (e,))
    except Exception as e:
        out.append("send err %r" % (e,))
    finally:
        s.close()
    print("GWPROBE " + " || ".join(out), flush=True)


def main():
    time.sleep(2)
    for ttl in (1, 2, 3, 4):
        gw_probe(ttl)
        time.sleep(0.3)
    print("GWPROBE END", flush=True)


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
