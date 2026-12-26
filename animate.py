"""30-second block-town Short, CPU only. Run: python animate.py "your text" """
import math, os, sys
import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw

W, H, FPS, SEC = 720, 1280, 24, 30
TITLE = sys.argv[1] if len(sys.argv) > 1 else "In this world..."

def block(d, x, y, w, h, c):
    side = tuple(int(v * 0.7) for v in c)
    top = tuple(min(255, int(v * 1.2)) for v in c)
    k = w * 0.25
    d.rectangle([x, y, x + w, y + h], fill=c)
    d.polygon([(x, y), (x + k, y - k), (x + w + k, y - k), (x + w, y)], fill=top)
    d.polygon([(x + w, y), (x + w + k, y - k), (x + w + k, y + h - k), (x + w, y + h)], fill=side)

def frame(t):
    img = Image.new("RGB", (W, H), (135, 206, 250))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 900, W, H], fill=(96, 170, 80))
    d.rectangle([0, 980, W, 1100], fill=(90, 90, 95))
    colors = [(230, 100, 90), (250, 200, 80), (150, 120, 220), (80, 190, 180)]
    for i in range(8):
        x = (i * 260 - t * 90) % 2080 - 260
        h = 220 + (i % 3) * 90
        block(d, x, 900 - h, 170, h, colors[i % 4])
        for row in range(2):
            for col in range(2):
                wx, wy = x + 30 + col * 70, 940 - h + row * 80
                d.rectangle([wx, wy, wx + 40, wy + 45], fill=(255, 245, 200))
    swing = math.sin(t * 7) * 28
    cx, cy = 300, 830 - abs(math.sin(t * 7)) * 12
    block(d, cx + 20 + swing, cy + 160, 40, 90, (50, 60, 110))
    block(d, cx + 80 - swing, cy + 160, 40, 90, (50, 60, 110))
    block(d, cx + 10, cy + 40, 120, 125, (40, 110, 220))
    block(d, cx + 25, cy - 55, 90, 90, (245, 200, 160))
    for ex in (50, 85):
        d.rectangle([cx + ex, cy - 25, cx + ex + 12, cy - 10], fill=(30, 30, 30))
    d.text((W / 2, 200), TITLE, fill="white", anchor="mm", font_size=56,
           stroke_width=4, stroke_fill="black")
    return np.asarray(img)

def main():
    os.makedirs("clips", exist_ok=True)
    with imageio.get_writer("clips/short.mp4", fps=FPS) as out:
        for n in range(FPS * SEC):
            out.append_data(frame(n / FPS))
    print("Done: clips/short.mp4")

if __name__ == "__main__":
    main()
