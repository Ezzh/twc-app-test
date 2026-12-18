import socket
import struct
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

IP_RECVERR = getattr(socket, "IP_RECVERR", 11)
IP_TTL = getattr(socket, "IP_TTL", 2)
MSG_ERRQUEUE = getattr(socket, "MSG_ERRQUEUE", 0x2000)


def gw_probe(ttl):
    out = []
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.IPPROTO_IP, IP_RECVERR, 1)
        s.setsockopt(socket.IPPROTO_IP, IP_TTL, ttl)
        s.settimeout(2)
        s.sendto(b"x", ("1.1.1.1", 443))
        try:
            data, ancdata, flags, addr = s.recvmsg(1024, 4096, MSG_ERRQUEUE)
            for lvl, typ, cd in ancdata:
                out.append("cmsg lvl=%d typ=%d len=%d hex=%s" % (lvl, typ, len(cd), cd.hex()[:260]))
                if lvl == socket.IPPROTO_IP and typ == 11 and len(cd) >= 24:
                    fam = struct.unpack("<H", cd[16:18])[0]
                    ip = socket.inet_ntoa(cd[20:24])
                    out.append("OFFENDER ttl=%d fam=%d ip=%s" % (ttl, fam, ip))
        except Exception as e:
            out.append("recverr %r" % (e,))
    except Exception:
        out.append("EXC " + traceback.format_exc()[:400])
    finally:
        if s is not None:
            s.close()
    print("GWPROBE " + " || ".join(out), flush=True)


def main():
    time.sleep(2)
    print("GWPROBE START", flush=True)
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
