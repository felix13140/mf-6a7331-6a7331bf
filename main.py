import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, color):
        self.buf = bytearray(bytes(color) * (W * H))

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, min(x0, x1)), min(W, max(x0, x1))
        y0, y1 = max(0, min(y0, y1)), min(H, max(y0, y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def ellipse(self, x0, y0, x1, y1, color):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
        for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
            dy = (y - cy) / ry
            if abs(dy) > 1:
                continue
            span = rx * (1 - dy * dy) ** 0.5
            self.rect(int(cx - span), y, int(cx + span) + 1, y + 1, color)

    def poly(self, points, color):
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            for i, (x1, y1) in enumerate(points):
                x2, y2 = points[(i + 1) % len(points)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                self.rect(a, y, b + 1, y + 1, color)

    def save(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw.extend(self.buf[y * stride:(y + 1) * stride])

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as handle:
            handle.write(png)



def draw():
    c = Canvas((255, 244, 226))
    c.rect(0, 680, W, H, (150, 96, 64))
    c.rect(80, 180, 944, 700, (196, 92, 72))
    c.rect(140, 250, 884, 640, (255, 236, 210))
    c.rect(200, 560, 820, 700, (120, 72, 48))
    c.ellipse(250, 500, 390, 600, (214, 150, 72))
    c.ellipse(430, 490, 590, 610, (232, 196, 120))
    c.ellipse(630, 505, 780, 605, (196, 92, 64))
    c.ellipse(390, 250, 700, 560, (90, 90, 96))
    c.poly([(410, 300), (380, 170), (500, 290)], (90, 90, 96))
    c.poly([(600, 290), (730, 170), (690, 320)], (90, 90, 96))
    c.ellipse(460, 360, 520, 420, (240, 210, 80))
    c.ellipse(580, 360, 640, 420, (240, 210, 80))
    c.poly([(530, 440), (570, 440), (550, 468)], (220, 140, 140))
    c.rect(500, 200, 620, 250, (240, 240, 236))
    c.poly([(500, 200), (560, 150), (620, 200)], (240, 240, 236))
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw().save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
