import argparse
import sys
import cv2
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description="统计图片尺寸")
parser.add_argument("folder", help="目标文件夹")
args = parser.parse_args()

src_folder = Path(args.folder)

files = sorted(list(src_folder.glob("*" + ".jpg")) + list(src_folder.glob("*" + ".png")) )

sizes = Counter()
bad = 0
for f in files:
    img = cv2.imread(str(f))
    if img is None:
        bad += 1
        print(f"无法读取此路径:{f}")
        continue
    h = img.shape[0]
    w = img.shape[1]
    size = f"{w}x{h}"
    sizes[size] += 1
print(f"总计{len(files)}张，{bad}张无法正常读取")

for size,n in sizes.most_common():
    print(size,n)
