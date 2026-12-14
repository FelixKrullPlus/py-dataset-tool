import argparse
import cv2 as cv
from pathlib import Path

parser = argparse.ArgumentParser(description="抽帧去重")
parser.add_argument("video",help="视频路径")
parser.add_argument("out",help="输出文件夹")
parser.add_argument("--every",type=int,default=10,help="隔多少帧抽一次")
args = parser.parse_args()

cap = cv.VideoCapture(args.video)
Path(args.out).mkdir(parents=True, exist_ok=True)

saved_count = 0
count = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    count += 1
    if (count-1)%(args.every) == 0:
        filename = f"frame_{count-1:06d}.jpg"
        filepath = Path(args.out) / filename
        if cv.imwrite(filepath, frame) :
            saved_count += 1
print(f"共读取{count}帧，保存{saved_count}张")



