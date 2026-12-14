"""Generate fake practice data that looks like frames exported from rosbags.

sample_data/
  raw/bag_a/frame_000000.png ...   640x480, YOLO labels next to images
  raw/bag_b/frame_000000.jpg ...   mixed sizes, file names collide with bag_a
  flight.mp4                       a short video with long near-static stretches
"""

from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent / "sample_data"
CLASSES = ["car", "person", "drone"]
rng = np.random.default_rng(0)


def draw_frame(w, h, t):
    img = np.full((h, w, 3), (70 + t % 40, 90, 60), np.uint8)
    boxes = []
    for _ in range(rng.integers(0, 4)):
        cls = int(rng.integers(0, len(CLASSES)))
        bw, bh = int(rng.integers(30, w // 4)), int(rng.integers(30, h // 4))
        x, y = int(rng.integers(0, w - bw)), int(rng.integers(0, h - bh))
        color = [(0, 0, 255), (0, 255, 0), (255, 0, 0)][cls]
        cv2.rectangle(img, (x, y), (x + bw, y + bh), color, -1)
        boxes.append(
            f"{cls} {(x + bw / 2) / w:.6f} {(y + bh / 2) / h:.6f} {bw / w:.6f} {bh / h:.6f}"  # noqa: E501
        )
    return img, boxes


def write_bag(name, n, ext, sizes):
    d = ROOT / "raw" / name
    d.mkdir(parents=True, exist_ok=True)
    for i in range(n):
        w, h = sizes[i % len(sizes)]
        img, boxes = draw_frame(w, h, i)
        stem = f"frame_{i:06d}"
        cv2.imwrite(str(d / f"{stem}.{ext}"), img)
        if i % 10 != 7:  # some frames were never labeled
            (d / f"{stem}.txt").write_text("\n".join(boxes) + ("\n" if boxes else ""))


def write_video(path, seconds=20, fps=30):
    w, h = 640, 360
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    x = 50
    for i in range(seconds * fps):
        moving = (i // (3 * fps)) % 2 == 1  # 3 s hovering, 3 s flying
        if moving:
            x = (x + 6) % (w - 80)
        img = np.full((h, w, 3), (90, 110, 80), np.uint8)
        cv2.rectangle(img, (x, 150), (x + 80, 210), (0, 0, 255), -1)
        noise = rng.integers(0, 3, img.shape, dtype=np.uint8)  # sensor noise
        vw.write(cv2.add(img, noise))
    vw.release()


if __name__ == "__main__":
    write_bag("bag_a", 60, "png", [(640, 480)])
    write_bag("bag_b", 40, "jpg", [(1280, 720), (640, 480), (1280, 720)])
    (ROOT / "classes.txt").write_text("\n".join(CLASSES) + "\n")
    write_video(ROOT / "flight.mp4")
    print("sample data written to", ROOT)
