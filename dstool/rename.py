"""把一个文件夹里的图片和对应的 YOLO 标签，按统一的新名字复制到目标文件夹。

为什么需要：不同 rosbag 导出的帧都叫 frame_000000.png，合到一起会互相覆盖。
改成 <前缀>_<6 位编号> 以后，每张图都有唯一的名字，标签 .txt 跟着图片一起改名。

用法：
    python dstool/rename.py sample_data/raw/bag_a sample_data/merged
    → sample_data/merged/bag_a_000000.png + bag_a_000000.txt ...

    python dstool/rename.py sample_data/raw/bag_b sample_data/merged --prefix sim --start 60
    → sim_000060.jpg ...（两批用同一个前缀时，用 --start 错开编号）

安全规则：
    - 只复制，不移动：原始数据永远不动。
    - 只要有一个目标文件已经存在，就一个都不复制，直接报错退出（退出码 1）。
"""
import argparse
import shutil
import sys
from pathlib import Path


def main():
    # ---------- 1. 读命令行参数 ----------
    parser = argparse.ArgumentParser(description="rename files in src and copy in to dst folder")
    parser.add_argument("src",help="src folder")
    parser.add_argument("dst",help="destination folder")
    parser.add_argument('--prefix',help="prefix of new file, default = src")
    parser.add_argument('--start',type=int,default=0,help="first index number in new files")
    args = parser.parse_args()

    src_folder = Path(args.src)

    # 没给 --prefix 时，用源文件夹的名字（sample_data/raw/bag_a → bag_a）
    if args.prefix is None:
        args.prefix = src_folder.name

    # ---------- 2. 找出所有图片 ----------
    # png 和 jpg 都要；必须排序，否则 glob 返回的顺序是乱的，编号就和原来的帧顺序对不上
    files = sorted(list(src_folder.glob("*" + ".jpg")) + list(src_folder.glob("*" + ".png")) )

    # ---------- 3. 先检查，一个文件都不动 ----------
    # 放在复制之前：要么全部复制，要么一个都不复制，不会留下复制了一半的文件夹
    # 这里算新名字的两行和第 4 部分重复，打包时会整理成函数
    for i, f in enumerate(files, start=args.start):
        new_name = f"{args.prefix}_{i:06d}{f.suffix}"     # 例：bag_a_000005.png
        new_path = Path(args.dst) / new_name
        if new_path.exists() or new_path.with_suffix('.txt').exists():
            sys.exit(f"路径{new_path}或{new_path.with_suffix('.txt')}已存在")

    # ---------- 4. 复制 ----------
    Path(args.dst).mkdir(parents=True, exist_ok=True)     # 目标文件夹不存在就新建，已存在也不报错
    for i, f in enumerate(files, start=args.start):       # f 是这一张图；i 只是新编号，不能拿来当 files 的下标
        label = f.with_suffix(".txt")                      # 同名标签：frame_000003.png → frame_000003.txt
        new_name = f"{args.prefix}_{i:06d}{f.suffix}"
        new_path = Path(args.dst) / new_name
        shutil.copy2(f, new_path)                          # copy2 连修改时间一起复制
        if label.exists():                                 # 有的帧没标注，没有 .txt 就只复制图片
            shutil.copy2(label, new_path.with_suffix('.txt'))
        print(f"{f} -> {new_path}  标签：{label.exists()}")


if __name__ == "__main__":
    main()
