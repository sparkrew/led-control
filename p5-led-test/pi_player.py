"""Standalone Raspberry Pi player for the 96-pixel square. Python 3.7+, no pip.

Stop server.py and close Chromium first. Run python3 p5-led-test/pi_player.py
or add a mode such as aurora. Use --fps 25 or --speed 0.5 to tune motion.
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
ART = ("aurora", "comets", "tide", "flare", "silk", "echoes")
MODES = ("off", "rainbow", "chase", "breathe") + ART
ANGLES = tuple(math.tau * (i + 0.5) / 96 for i in range(96))
HEIGHT = tuple(max(0, min(1, (i - 23.5) / 24, (95.5 - i) / 24)) for i in range(96))
WHEEL = tuple(bytes(round(c * 166) for c in colorsys.hsv_to_rgb(h / 768, 1, 1))
              for h in range(768))


def pulse(x, width):
    return math.exp(-(((x + 48) % 96 - 48) / width) ** 2)


def tail(x):
    distance = x % 96
    if distance < 48:
        return math.exp(-max(distance - 1, 0) / 10)
    return pulse(x + 1, 1.6)


def art_frame(mode, elapsed):
    # One loop matches the eight-second Light Studies preview.
    t = (elapsed / 8 + 0.04) % 1
    a = math.tau * t
    sin, cos = math.sin, math.cos
    if mode == "silk":
        centers = (14 + 18*sin(a), 44 + 10*cos(2*a), 72 + 17*cos(a), 94 + 13*sin(2*a))
        blobs = [(center, 12 + 4*sin(a+k)) for k, center in enumerate(centers)]
    frame = bytearray(512)
    for i, (z, offset) in enumerate(zip(ANGLES, OFFSETS)):
        if mode == "aurora":
            wave = 0.5 + 0.5*sin(3*z - a + 1.5*sin(2*z + a))
            u, v, w = wave**2, (1-wave)**2, 0.2 + 0.7*cos(z+a)**4
            rgb = (108*v + 20*w, 230*u + 20*v + 120*w, 141*u + 220*v + 165*w)
        elif mode == "comets":
            x, y = 192*t + 12 - i, i + 96*t - 61
            u, v, w = tail(x), tail(y), pulse(x, 1.25) + pulse(y, 1.25)
            rgb = (255*u + 150*w, 66*u + 172*v + 185*w, 10*u + 255*v + 195*w)
        elif mode == "tide":
            h = 0.52 + 0.32*sin(2*a) + 0.055*sin(5*z - 3*a) - HEIGHT[i]
            u = max(0, min(1, h*12 + 0.45))
            v = (0.5 + 0.5*sin(4*z + 3*a))**2 * max(0, min(1, h*7))
            w = math.exp(-(h/0.085)**2)
            rgb = (12 + 80*w, 15 + 51*u + 152*v + 250*w, 65 + 195*u + 120*v + 255*w)
        elif mode == "flare":
            f = (0.5 + 0.5*cos(4*z - 0.5*sin(a)))**3 * (0.65 + 0.32*sin(5*a + 3*z))
            f += 0.065 * (1 + sin(7*z + 4*a))**2
            u, v, w = min(1, f*3 + 0.05), f**1.6, f**5
            rgb = (235*u + 70*v + 115*w, 15*u + 185*v + 140*w, u + 23*v + 95*w)
        elif mode == "silk":
            u, v, w, b = (pulse(i-c, width) for c, width in blobs)
            rgb = (255*u + 56*v + 250*w + 255*b, 6*v + 33*w + 60*b, 90*u + 235*v + 12*w + 177*b)
        else:  # Echoes split at the bottom and meet at the top.
            d = abs((i + 48 - 11.5) % 96 - 48) - 96*t
            u, v, w = (pulse(d+k, 2.4) + 0.32*pulse(d+k+5, 3) for k in (0, 32, 64))
            rgb = (213*u + 33*v + 8*w, 255*u + 234*v + 144*w, 103*u + 140*v + 126*w)
        frame[offset:offset+3] = bytes(min(255, int(c)) for c in rgb)
    return frame


def render(mode, elapsed):
    if mode in ART:
        return art_frame(mode, elapsed)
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
        print("4 Aurora | 5 Twin Comets | 6 Tide Pool | 7 Solar Flare | 8 Liquid Silk | 9 Echoes")
    try:
        if keyboard:
            tty.setcbreak(sys.stdin)
        while True:
            if keyboard and select.select([sys.stdin], [], [], 0)[0]:
                key = sys.stdin.read(1)
                if key in ("q", "Q", ""):
                    break
                if key in "0123456789":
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
