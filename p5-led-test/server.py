"""Local p5.js to Art-Net bridge for the 24-section RGB tube."""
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
PIXEL_MAP = [
    73, 1, 75, 2, 77, 3,
    79, 4, 81, 5, 83, 84,
    85, 86, 87, 8, 89, 9,
    91, 92, 93, 94, 95, 96,
]

BLACK = bytes(512)
state = (BLACK, 0.0)


def map_pixels(rgb):
    frame = bytearray(512)
    for i, address in enumerate(PIXEL_MAP):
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

    def do_POST(self):
        global state
        if self.path != "/led":
            self.send_error(404)
            return
        if self.headers.get("Content-Length") != "72":
            self.send_error(400)
            return
        rgb = self.rfile.read(72)
        if len(rgb) != 72:
            self.send_error(400)
            return

        state = (map_pixels(rgb), time.monotonic())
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
