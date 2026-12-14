"""统计一个文件夹里的图片和 YOLO 标签，训练前先看清楚数据长什么样。

为什么需要：训练前要回答三个问题
    1. 图片尺寸统一吗？不统一的话，送进模型前要缩放或 letterbox。
    2. 每个类别有多少个框？某一类特别少（类别不平衡），模型就学不好这一类。
    3. 有多少张图没标？漏标的图要补标或剔除，否则模型会以为“这里什么都没有”。

用法：
    python dstool/stats.py sample_data/raw/bag_a
    python dstool/stats.py sample_data/raw/bag_a --classes sample_data/classes.txt

YOLO 标签格式：和图片同名的 .txt，一行一个框：
    类别编号 中心x 中心y 宽 高      （例：1 0.335938 0.091667 0.150000 0.112500）
"""
import argparse
import sys
import cv2
from collections import Counter
from pathlib import Path


def main():
    # ---------- 1. 读命令行参数 ----------
    parser = argparse.ArgumentParser(description="统计图片尺寸及标签")
    parser.add_argument("folder", help="目标文件夹")
    # 标签里只有编号；编号对应什么名字记在 classes.txt 里（第 0 行是 0 号）。不给就打印编号
    parser.add_argument("--classes",help="分类文件的路径，一行一个类名")
    args = parser.parse_args()

    src_folder = Path(args.folder)

    # ---------- 2. 找出所有图片 ----------
    files = sorted(list(src_folder.glob("*.jpg")) + list(src_folder.glob("*.png")) )

    # ---------- 3. 逐张统计 ----------
    sizes = Counter()          # 尺寸字符串 → 张数，例：{"1280x720": 27, "640x480": 13}
    classes = Counter()        # 类别编号 → 框数，例：{0: 15, 1: 24, 2: 33}
    bad_count = 0              # 读不出来的图（文件坏了，或者不是图片）
    missing_count = 0          # 没有 .txt 的图：没人标过（漏标）
    empty_count = 0            # 有 .txt 但是空的：标过了，图里确实没有目标（负样本，正常）

    for f in files:
        # 读图。读不出来时 imread 不报错，只返回 None，所以要自己检查
        img = cv2.imread(str(f))
        if img is None:
            bad_count += 1
            print(f"无法读取此路径:{f}")
            continue                       # 一张坏图不该让整个统计停下：跳过它，继续下一张

        # 尺寸：shape 是 (高, 宽, 通道数)，高在前；写成字符串时习惯宽在前
        h = img.shape[0]
        w = img.shape[1]
        size = f"{w}x{h}"
        sizes[size] += 1


        # 标签：同名 .txt，frame_000003.png → frame_000003.txt
        label = f.with_suffix('.txt')
        if not label.exists():
            missing_count += 1
        else:
            # 只有标签存在时才能读；read_text 读出整个文件，splitlines 按行切成列表，一行一个框
            lines = label.read_text().splitlines()
            if len(lines) == 0:
                empty_count += 1
            # 内层循环：外层每圈是一张图，这里每圈是这张图里的一个框
            # 空标签时 lines 是空列表，这个循环一圈都不转，不需要特别处理
            for line in lines:
                parts = line.split()           # 按空格切开：['1', '0.335938', ...]
                part = int(parts[0])           # 第一个是类别编号；切出来是字符串 '1'，要转成整数
                classes[part] += 1


    # ---------- 4. 打印结果（都在循环外面：所有图统计完才打印一次） ----------
    print(
    f"""
总计张数:{len(files)}
无法正常读取张数:{bad_count}
没有标签的图片张数:{missing_count}
空标签张数:{empty_count}
"""
    )

    print("图片尺寸及对应数量：")
    for size,n in sizes.most_common():     # 按张数从多到少
        print(size,n)

    # 给了 --classes 就把编号换成名字，否则打印编号
    # 注意 else 要和 if 对齐；和 for 对齐就变成了 for...else，意思完全不同
    if  args.classes is not None:
        names = Path(args.classes).read_text().splitlines()   # ['car', 'person', 'drone']
        print(f"框总数:{sum(classes.values())}\n")
        for item, i in sorted(classes.items()):              # 按编号从小到大
            print(names[item], i)                             # names[1] → 'person'
    else:
        print(f"框总数:{sum(classes.values())}\n")
        for item, i in sorted(classes.items()):
            print(item, i)


if __name__ == "__main__":
    main()
