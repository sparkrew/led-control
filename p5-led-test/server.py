"""Local p5.js to Art-Net bridge for up to four daisy-chained RGB tubes."""
import json
import socket
import struct
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

IP = "192.168.60.22"
BROADCAST = "192.168.60.255"
LOCAL_IP = "192.168.60.2"
PORT = 6454

# One-based RGB groups in physical order, starting at the cable end.
PIXEL_MAP = list(range(25, 49))  # Lower tube, controller end to joint.

BLACK = bytes(512)
state = (BLACK, 0.0)


def map_pixels(rgb, addresses=PIXEL_MAP):
    frame = bytearray(512)
    for i, address in enumerate(addresses):
        start = (address - 1) * 3
        frame[start:start + 3] = rgb[i * 3:i * 3 + 3]
    return bytes(frame)


def send_frames(sock, stop):
    sequence = 1
    sync = b"Art-Net\x00\x00\x52\x00\x0e\x00\x00"
    while not stop.is_set():
        data, updated = state
        if time.monotonic() - updated > 2:
            data = BLACK

        for universe in range(152, 160):
            packet = b"Art-Net\x00"
            packet += struct.pack("<H", 0x5000)
            packet += struct.pack(">H", 14)
            packet += bytes([sequence, 0])
            packet += struct.pack("<H", universe)
            packet += struct.pack(">H", len(data))
            sock.sendto(packet + data, (IP, PORT))

        sock.sendto(sync, (BROADCAST, PORT))
        sequence = sequence % 255 + 1
        stop.wait(1 / 30)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).parent.resolve()), **kwargs)

    def do_GET(self):
        if self.path == "/first-map":
            body = json.dumps(PIXEL_MAP).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def do_POST(self):
        global state
        if self.path == "/probe":
            # Calibration lights one set of RGB groups at a time on the chain.
            addresses = range(1, 171)
        elif self.path == "/led":
            addresses = PIXEL_MAP
            if "X-Tube-Map" in self.headers:
                try:
                    extra = [int(x) for x in self.headers["X-Tube-Map"].split(",")]
                except ValueError:
                    self.send_error(400, "Invalid group numbers")
                    return
                addresses = PIXEL_MAP + extra
                if (len(extra) not in (24, 48, 72)
                        or len(set(addresses)) != len(addresses)
                        or not all(1 <= a <= 170 for a in addresses)):
                    self.send_error(400, "Use 24 distinct RGB groups per tube from 1 to 170")
                    return
        else:
            self.send_error(404)
            return

        size = 3 * len(addresses)
        if self.headers.get("Content-Length") != str(size):
            self.send_error(400)
            return
        rgb = self.rfile.read(size)
        if len(rgb) != size:
            self.send_error(400)
            return

        state = (map_pixels(rgb, addresses), time.monotonic())
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


def main():
    global state
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock, HTTPServer(
        ("127.0.0.1", 8000), Handler
    ) as server:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind((LOCAL_IP, PORT))
        stop = threading.Event()
        thread = threading.Thread(target=send_frames, args=(sock, stop), daemon=True)
        thread.start()
        print("Open http://127.0.0.1:8000 in Chromium")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            state = (BLACK, 0.0)
            time.sleep(0.3)
            stop.set()
            thread.join()


if __name__ == "__main__":
    main()
