#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone -- make.fun entry.

Draws a funny phone lock screen (stdlib only) and writes it as one PNG,
exactly 1024x1024, to $MAKEFUN_OUTPUT_DIR/entry.png.

The joke: two lock-screen notifications from Mum and Dad, each of whom has
told the family you have a different prestigious job, stacked above a bank
alert showing $1.87 -- right before family dinner.
"""
import hashlib
import os
import struct
import sys
import zlib

W = 1024
H = 1024
MAX_BYTES = 1048576

# ---------------------------------------------------------------- font ----
# Small 5x7 bitmap font, defined here. Each glyph is 7 rows of 5 chars.
# '#' = pixel on, '.' = off. Covers A-Z, a-z, 0-9 and common punctuation.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
}

# Glyphs 'g', 'j', 'p', 'q', 'y' and ',' use 8 rows (descenders); the
# renderer handles rows beyond 7 by drawing them one row lower.
GLYPH_H = 7


# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def blend(self, x, y, r, g, b, a=255):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        if a >= 255:
            i = (y * self.w + x) * 3
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b
            return
        if a <= 0:
            return
        i = (y * self.w + x) * 3
        self.px[i] = (r * a + self.px[i] * (255 - a)) // 255
        self.px[i + 1] = (g * a + self.px[i + 1] * (255 - a)) // 255
        self.px[i + 2] = (b * a + self.px[i + 2] * (255 - a)) // 255

    def rect(self, x, y, w, h, color, a=255):
        r, g, b = color
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            if a >= 255:
                for xx in range(x0, x1):
                    i = base + (xx - x0) * 3
                    self.px[i] = r
                    self.px[i + 1] = g
                    self.px[i + 2] = b
            else:
                for xx in range(x0, x1):
                    self.blend(xx, yy, r, g, b, a)

    def hline(self, x0, x1, y, color, a=255):
        self.rect(x0, y, x1 - x0, 1, color, a)

    def circle(self, cx, cy, rad, color, a=255):
        r, g, b = color
        for yy in range(cy - rad, cy + rad + 1):
            dy = yy - cy
            dx = int((rad * rad - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, dx * 2 + 1, 1, (r, g, b), a)

    def rounded_rect(self, x, y, w, h, rad, color, a=255):
        r, g, b = color
        for yy in range(y, y + h):
            if yy < y + rad:
                dy = rad - (yy - y)
                dx = int((rad * rad - dy * dy) ** 0.5)
                x0 = x + rad - dx
                x1 = x + w - rad + dx
            elif yy >= y + h - rad:
                dy = rad - (y + h - 1 - yy)
                dx = int((rad * rad - dy * dy) ** 0.5)
                x0 = x + rad - dx
                x1 = x + w - rad + dx
            else:
                x0 = x
                x1 = x + w
            self.rect(x0, yy, x1 - x0, 1, (r, g, b), a)

    def text(self, x, y, s, scale, color, a=255):
        """Draw string s with its top-left at (x, y). Returns width used."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == '#':
                        self.rect(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, color, a)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centered(self, cx, y, s, scale, color, a=255):
        w = self.text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, color, a)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if len(trial) * 6 * scale - scale <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- png ------
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------- drawing ----
WHITE = (255, 255, 255)
DARK = (20, 20, 24)
GREY = (110, 110, 118)


def draw_wallpaper(cv):
    # Vertical gradient: deep indigo -> purple -> warm rose.
    stops = [(0, (24, 32, 88)), (430, (96, 44, 138)),
             (760, (168, 58, 122)), (1024, (226, 92, 104))]
    for y in range(H):
        for si in range(len(stops) - 1):
            y0, c0 = stops[si]
            y1, c1 = stops[si + 1]
            if y0 <= y <= y1:
                t = (y - y0) / max(1, y1 - y0)
                r = int(c0[0] + (c1[0] - c0[0]) * t)
                g = int(c0[1] + (c1[1] - c0[1]) * t)
                b = int(c0[2] + (c1[2] - c0[2]) * t)
                break
        cv.rect(0, y, W, 1, (r, g, b))
    # Soft bokeh circles, like a photo wallpaper.
    for (cx, cy, rad, alpha) in [
            (150, 180, 120, 22), (880, 260, 150, 18), (760, 90, 70, 26),
            (90, 620, 170, 16), (950, 700, 110, 20), (420, 60, 60, 24),
            (560, 950, 190, 14), (180, 940, 90, 18)]:
        cv.circle(cx, cy, rad, WHITE, alpha)


def draw_status_bar(cv):
    # Time on the left.
    cv.text(48, 30, "9:41", 3, WHITE)
    # Right side: 5G, signal bars, battery.
    cv.text(800, 30, "5G", 3, WHITE)
    bx = 868
    for i, bh in enumerate((8, 13, 18, 23)):
        cv.rect(bx + i * 9, 30 + 23 - bh, 6, bh, WHITE)
    # Battery outline, nearly empty (3%), red fill.
    cv.rect(928, 32, 56, 26, WHITE)
    cv.rect(930, 34, 52, 22, (24, 32, 88))
    cv.rect(930, 34, 3, 22, (255, 59, 48))
    cv.rect(984, 40, 6, 10, WHITE)


def draw_lock(cv):
    # Small padlock above the clock: shackle arch + body + keyhole.
    cx = W // 2
    cv.rect(cx - 15, 96, 6, 24, WHITE)
    cv.rect(cx + 9, 96, 6, 24, WHITE)
    cv.rect(cx - 15, 94, 30, 6, WHITE)
    cv.rounded_rect(cx - 19, 118, 38, 28, 6, WHITE)
    cv.rect(cx - 3, 128, 6, 10, (24, 32, 88))


def draw_notification(cv, y, icon_color, icon_letter, app, when, message):
    card_h = 138
    cv.rounded_rect(32, y, 960, card_h, 30, (255, 255, 255), 232)
    # App icon.
    cv.rounded_rect(56, y + 20, 62, 62, 16, icon_color)
    cv.text_centered(56 + 31, y + 38, icon_letter, 3, WHITE)
    # App name + time.
    cv.text(136, y + 24, app, 3, DARK)
    w = cv.text_width(when, 3)
    cv.text(968 - w, y + 24, when, 3, GREY)
    # Message, wrapped to two lines.
    lines = wrap_text(message, 3, 960 - 136 - 24)
    for i, line in enumerate(lines[:2]):
        cv.text(136, y + 60 + i * 26, line, 3, (40, 40, 46))
    return y + card_h


def draw(cv):
    draw_wallpaper(cv)
    draw_status_bar(cv)
    draw_lock(cv)
    # Big clock + date.
    cv.text_centered(W // 2, 168, "9:41", 15, WHITE)
    cv.text_centered(W // 2, 300, "Saturday, December 6", 3, WHITE, 235)
    # Notification stack: the joke.
    y = 350
    y = draw_notification(cv, y, (52, 199, 89), "M", "Messages - Mum", "now",
                          "I told everyone you're a doctor now. "
                          "Don't mess this up at dinner.")
    y = draw_notification(cv, y + 14, (52, 199, 89), "M", "Messages - Dad", "now",
                          "Ignore your mother. You're a lawyer. "
                          "A rich one.")
    y = draw_notification(cv, y + 14, (17, 17, 19), "$", "Wallet", "now",
                          "Low balance alert: $1.87 left in "
                          "your account.")
    y = draw_notification(cv, y + 14, (255, 59, 48), "6", "Calendar", "now",
                          "Family dinner - TODAY at 6:00 PM. "
                          "Good luck.")
    # Bottom hint + home indicator.
    cv.text_centered(W // 2, 962, "Swipe up to open", 2, WHITE, 200)
    cv.rounded_rect(W // 2 - 90, 990, 180, 8, 4, WHITE, 230)


def self_check(out_path):
    """Gate: the written file must be a valid 1024x1024 PNG <= 1 MiB."""
    with open(out_path, 'rb') as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        print("FAIL: entry.png is %d bytes, over the 1 MiB cap" % len(data),
              file=sys.stderr)
        return False
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        print("FAIL: entry.png lacks PNG magic bytes", file=sys.stderr)
        return False
    w, h = struct.unpack('>II', data[16:24])
    if (w, h) != (W, H):
        print("FAIL: entry.png is %dx%d, expected 1024x1024" % (w, h),
              file=sys.stderr)
        return False
    print("self-check OK: %dx%d PNG, %d bytes, sha256 %s"
          % (w, h, len(data), hashlib.sha256(data).hexdigest()))
    return True


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    out_path = os.path.join(out_dir, "entry.png")
    cv = Canvas(W, H)
    draw(cv)
    n = write_png(cv, out_path)
    print("wrote %s (%d bytes)" % (out_path, n))
    return 0 if self_check(out_path) else 1


if __name__ == "__main__":
    sys.exit(main())
