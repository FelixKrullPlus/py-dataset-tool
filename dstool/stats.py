import argparse
import sys
import cv2
from collections import Counter
from pathlib import Path

parser = argparse.ArgumentParser(description="统计图片尺寸及标签")
parser.add_argument("folder", help="目标文件夹")
parser.add_argument("--classes",help="分类文件的路径，一行一个类名")
args = parser.parse_args()

src_folder = Path(args.folder)

files = sorted(list(src_folder.glob("*.jpg")) + list(src_folder.glob("*.png")) )

sizes = Counter()
classes = Counter()
bad_count = 0
missing_count = 0
empty_count = 0

for f in files:
    img = cv2.imread(str(f))
    if img is None:
        bad_count += 1
        print(f"无法读取此路径:{f}")
        continue
    h = img.shape[0]
    w = img.shape[1]
    size = f"{w}x{h}"
    sizes[size] += 1


    label = f.with_suffix('.txt')
    if not label.exists():
        missing_count += 1
    else:
        lines = label.read_text().splitlines()
        if len(lines) == 0:
            empty_count += 1
        for line in lines:
            parts = line.split()
            part = int(parts[0])
            classes[part] += 1


print(
f"""
总计张数:{len(files)}
无法正常读取张数:{bad_count}
没有标签的图片张数:{missing_count}
空标签张数:{empty_count}
"""
)

print("图片尺寸及对应数量：")
for size,n in sizes.most_common():
    print(size,n)

if  args.classes is not None:
    names = Path(args.classes).read_text().splitlines()
    print(f"框总数:{sum(classes.values())}\n")
    for item, i in sorted(classes.items()):
        print(names[item], i)
else:
        print(f"框总数:{sum(classes.values())}\n")
        for item, i in sorted(classes.items()):
            print(item, i)
