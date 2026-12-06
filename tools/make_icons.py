"""Generate extension icons (PNG) with the Python standard library only.

Blue rounded square + white document sheet + download arrow.
Run: python tools/make_icons.py
"""
import math
import os
import struct
import zlib

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "extension", "icons")
SIZES = (16, 32, 48, 128)
SS = 4  # supersampling factor for anti-aliasing

BLUE = (51, 112, 255)       # #3370FF  Feishu blue
BLUE_DEEP = (22, 79, 214)   # slight gradient end
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def rounded_rect(x, y, w, h, r):
    return x >= 0 and y >= 0 and x <= w and y <= h


def inside_round_rect(px, py, x0, y0, x1, y1, r):
    if px < x0 or px > x1 or py < y0 or py > y1:
        return False
    cx = min(max(px, x0 + r), x1 - r)
    cy = min(max(py, y0 + r), y1 - r)
    dx = px - cx
    dy = py - cy
    return dx * dx + dy * dy <= r * r


def shade(size, px, py):
    """Return RGBA for a sample point in a size x size canvas."""
    s = size
    # ---- background: rounded square covering the whole canvas
    radius = s * 0.22
    if not inside_round_rect(px, py, 0, 0, s, s, radius):
        return (0, 0, 0, 0)
    t = (px + py) / (2.0 * s)
    bg = lerp(BLUE, BLUE_DEEP, t)
    color = bg

    # ---- document sheet: centred, slightly above middle
    dw = s * 0.44
    dh = s * 0.52
    dx0 = (s - dw) / 2.0
    dy0 = s * 0.17
    dx1 = dx0 + dw
    dy1 = dy0 + dh
    sheet_r = s * 0.06
    if inside_round_rect(px, py, dx0, dy0, dx1, dy1, sheet_r):
        color = WHITE
        # three grey text lines inside the sheet
        line_h = max(s * 0.035, s * 0.03)
        for i in range(3):
            ly = dy0 + dh * (0.28 + i * 0.19)
            lx0 = dx0 + dw * 0.16
            lx1 = dx1 - dw * (0.16 if i < 2 else 0.40)
            if lx0 <= px <= lx1 and ly <= py <= ly + line_h:
                color = lerp(WHITE, (120, 145, 190), 0.85)

    # ---- download badge: circle at bottom-right of the sheet
    bcx = s * 0.70
    bcy = s * 0.74
    br = s * 0.245
    ddx = px - bcx
    ddy = py - bcy
    dist = math.hypot(ddx, ddy)
    if dist <= br:
        color = WHITE
        # arrow: vertical stem + head + baseline
        stem_w = s * 0.055
        stem_top = bcy - br * 0.58
        stem_bot = bcy + br * 0.28
        if abs(ddx) <= stem_w / 2 and stem_top <= py <= stem_bot:
            color = BLUE
        # arrow head (triangle)
        if stem_bot - s * 0.005 <= py <= stem_bot + br * 0.42:
            span = (py - stem_bot) / (br * 0.42)
            half = (1.0 - span) * br * 0.52
            if abs(ddx) <= half:
                color = BLUE
        # baseline bar under the arrow
        bar_y0 = bcy + br * 0.52
        bar_y1 = bar_y0 + s * 0.05
        bar_half = br * 0.62
        if bar_y0 <= py <= bar_y1 and abs(ddx) <= bar_half:
            color = BLUE
    return (color[0], color[1], color[2], 255)


def render(size):
    """Supersampled render -> RGBA byte rows."""
    hi = size * SS
    samples = []
    for y in range(size):
        row = []
        for x in range(size):
            r = g = b = a = 0
            for sy in range(SS):
                for sx in range(SS):
                    px = x + (sx + 0.5) / SS
                    py = y + (sy + 0.5) / SS
                    c = shade(size, px, py)
                    r += c[0] * c[3]
                    g += c[1] * c[3]
                    b += c[2] * c[3]
                    a += c[3]
            n = SS * SS
            if a == 0:
                row.append((0, 0, 0, 0))
            else:
                row.append((r // a, g // a, b // a, a // n))
        samples.append(row)
    return samples


def write_png(path, size, rows):
    raw = bytearray()
    for row in rows:
        raw.append(0)  # filter type 0
        for (r, g, b, a) in row:
            raw += bytes((r, g, b, a))
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", compressed)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for size in SIZES:
        rows = render(size)
        path = os.path.join(OUT_DIR, "icon-%d.png" % size)
        write_png(path, size, rows)
        print("%-40s %d bytes" % (path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
