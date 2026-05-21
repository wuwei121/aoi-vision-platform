from pathlib import Path

import cv2
import numpy as np


SAMPLE_DIR = Path(__file__).resolve().parents[1] / "static" / "samples"


def draw_washer(defects=False):
    image = np.full((480, 640, 3), 228, dtype=np.uint8)
    cv2.circle(image, (320, 240), 150, (168, 174, 178), -1)
    cv2.circle(image, (320, 240), 58, (228, 228, 228), -1)
    cv2.circle(image, (320, 240), 150, (118, 124, 128), 3)
    cv2.circle(image, (320, 240), 58, (118, 124, 128), 3)
    if defects:
        cv2.circle(image, (255, 170), 13, (46, 46, 46), -1)
        cv2.rectangle(image, (390, 282), (430, 302), (52, 52, 52), -1)
        cv2.line(image, (230, 310), (285, 336), (245, 245, 245), 7)
        cv2.circle(image, (372, 155), 9, (42, 42, 42), -1)
    return image


def draw_pcb_ng():
    image = np.full((480, 640, 3), (76, 132, 92), dtype=np.uint8)
    cv2.rectangle(image, (42, 42), (598, 438), (88, 150, 106), -1)
    for x in range(90, 570, 80):
        cv2.line(image, (x, 90), (x + 38, 390), (126, 178, 132), 3)
    for y in range(110, 400, 72):
        cv2.circle(image, (150, y), 12, (188, 158, 70), -1)
        cv2.circle(image, (490, y), 12, (188, 158, 70), -1)
    cv2.line(image, (260, 120), (370, 205), (35, 38, 35), 9)
    cv2.rectangle(image, (420, 260), (455, 298), (32, 32, 32), -1)
    cv2.circle(image, (210, 350), 16, (226, 226, 188), -1)
    return image


def draw_surface_ng():
    image = np.full((480, 640, 3), 185, dtype=np.uint8)
    cv2.line(image, (150, 170), (330, 188), 42, 8)
    cv2.circle(image, (440, 260), 22, 44, -1)
    cv2.rectangle(image, (238, 310), (298, 342), 232, -1)
    return image


def main():
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    samples = {
        "washer_001.png": draw_washer(defects=False),
        "washer_002.png": draw_washer(defects=True),
        "pcb_001.png": draw_pcb_ng(),
        "surface_001.png": draw_surface_ng(),
    }
    for filename, image in samples.items():
        cv2.imencode(".png", image)[1].tofile(str(SAMPLE_DIR / filename))
    print(f"Generated {len(samples)} sample images in {SAMPLE_DIR}")


if __name__ == "__main__":
    main()
