"""Standalone Raspberry Pi player for the 96-pixel square. Python 3.7+, no pip.

Stop server.py and close Chromium first. Run python3 p5-led-test/pi_player.py
or add chase, breathe or rainbow. Use --fps 25 or --speed 0.5 to tune motion.
The default mirrors the original bridge on outputs 1-8. Use --out1-only
to send just universe 152. This player ignores browser calibration edits.
"""
import argparse
import colorsys
import math
import select
import signal
import socket
import struct
import sys
import termios
import time
import tty

TARGET = ("192.168.60.22", 6454)
SYNC_TARGET = ("192.168.60.255", 6454)
SYNC = b"Art-Net\0\x00\x52\x00\x0e\0\0"
GROUPS = (*range(25, 49), *range(73, 97), *range(1, 25),
          *range(49, 55), 115, *range(56, 73))
OFFSETS = tuple((group - 1) * 3 for group in GROUPS)
BLACK = bytes(512)
MODES = ("off", "rainbow", "chase", "breathe")
WHEEL = tuple(bytes(round(c * 166) for c in colorsys.hsv_to_rgb(h / 768, 1, 1))
              for h in range(768))


def render(mode, elapsed):
    frame = bytearray(512)
    if mode == "rainbow":
        phase = int(elapsed * 192)
        for i, offset in enumerate(OFFSETS):
            frame[offset:offset + 3] = WHEEL[(phase + 8 * i) % 768]
    elif mode == "chase":
        # Crossfade between neighbors, including the closing corner.
        pos = (elapsed * 7.5) % 96
        i = int(pos)
        blend = round(120 * (pos - i))
        for index, level in ((i, 120 - blend), ((i + 1) % 96, blend)):
            offset = OFFSETS[index]
            frame[offset:offset + 3] = bytes([level]) * 3
    elif mode == "breathe":
        level = round(88 + 88 * math.sin(elapsed * 2.4))
        for offset in OFFSETS:
            frame[offset] = level
    return frame


class Output:
    def __init__(self, sock, universes):
        self.sock = sock
        self.sequence = 1
        self.packets = []
        for universe in universes:
            packet = bytearray(530)
            packet[:12] = b"Art-Net\0\x00\x50\x00\x0e"
            struct.pack_into("<H", packet, 14, universe)
            struct.pack_into(">H", packet, 16, 512)
            self.packets.append(packet)

    def send(self, frame):
        for packet in self.packets:
            packet[12] = self.sequence
            packet[18:] = frame
            self.sock.sendto(packet, TARGET)
        self.sock.sendto(SYNC, SYNC_TARGET)
        self.sequence = self.sequence % 255 + 1


def play(output, args):
    mode = args.mode
    interval = 1 / args.fps
    start = deadline = time.monotonic()
    keyboard = sys.stdin.isatty()
    if keyboard:
        saved = termios.tcgetattr(sys.stdin)
        print("0 off | 1 rainbow | 2 chase | 3 breathe | q quit")
    try:
        if keyboard:
            tty.setcbreak(sys.stdin)
        while True:
            if keyboard and select.select([sys.stdin], [], [], 0)[0]:
                key = sys.stdin.read(1)
                if key in ("q", "Q", ""):
                    break
                if key in "0123":
                    mode = MODES[int(key)]
                    start = time.monotonic()
            output.send(render(mode, (time.monotonic() - start) * args.speed))
            deadline += interval
            now = time.monotonic()
            if now > deadline:
                # Skip missed frames instead of sending a burst.
                deadline += (int((now - deadline) / interval) + 1) * interval
            time.sleep(max(0, deadline - now))
    finally:
        if keyboard:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, saved)
        for _ in range(3):
            output.send(BLACK)
            time.sleep(0.04)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="rainbow", choices=MODES)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--out1-only", action="store_true")
    args = parser.parse_args()
    if not (1 <= args.fps <= 40 and 0 < args.speed <= 10):
        parser.error("Use 1–40 fps and speed above 0 up to 10.")
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        try:
            sock.bind(("192.168.60.2", 6454))
        except OSError as exc:
            parser.error(f"{exc}. Check Ethernet IP 192.168.60.2 and stop server.py.")
        try:
            play(Output(sock, [152] if args.out1_only else range(152, 160)), args)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
