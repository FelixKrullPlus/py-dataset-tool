import argparse
import numpy as np
import cv2 as cv
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="抽帧去重")
    parser.add_argument("video",help="视频路径")
    parser.add_argument("out",help="输出文件夹")
    parser.add_argument("--every",type=int,default=10,help="隔多少帧抽一次")
    parser.add_argument("--thresh",type=float,default=1.0,help="MAE方法下判断帧重复的阈值")
    args = parser.parse_args()

    cap = cv.VideoCapture(args.video)
    Path(args.out).mkdir(parents=True, exist_ok=True)

    count = 0
    saved_count = 0
    skipped_count = 0
    lastsaved = None

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        count += 1
        if (count-1)%(args.every) == 0:
            frame_astype = frame.astype(np.int16)
            if lastsaved is None or np.abs(frame_astype-lastsaved).mean() > args.thresh:
                filename = f"frame_{count-1:06d}.jpg"
                filepath = Path(args.out) / filename
                if cv.imwrite(filepath, frame) :
                    saved_count += 1
                    lastsaved = frame_astype
            else:
                skipped_count += 1
    print(f"共读取{count}帧，保存{saved_count}张,因重复跳过{skipped_count}张")


if __name__ == "__main__":
    main()
