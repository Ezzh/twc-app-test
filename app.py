import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def main():
    time.sleep(15)
    print("NN4 ARP1 " + open("/proc/net/arp").read().replace("\n", " | "), flush=True)
    time.sleep(15)
    print("NN4 ARP2 " + open("/proc/net/arp").read().replace("\n", " | "), flush=True)
    print("NN4 END", flush=True)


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
