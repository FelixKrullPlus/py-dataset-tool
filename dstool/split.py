"""把一个文件夹里的图片和对应的 YOLO 标签，用固定随机种子划分成 train 和 val。

为什么需要：训练集给模型学，验证集用模型没见过的图检查它学得怎么样。
直接按顺序切会让 train 几乎全是 bag_a、val 全是 bag_b，所以要先打乱再切。

为什么要固定种子，还要先排序：
    - 每次划分不一样的话，上次在 val 的图这次可能进了 train，模型等于提前看过考题（数据泄漏），
      val 分数虚高；而且改了参数后分数变了，也分不清是参数的作用还是 val 换了。
    - 种子固定的是“怎么洗牌”，sorted 固定的是“洗牌前的初始顺序”。glob 的顺序由文件系统决定，
      换一台电脑可能不同；两个都固定，任何电脑上的划分结果都一样。

用法：
    ds-split sample_data/merged sample_data/out
    → sample_data/out/train/（80 张图 + 标签）  sample_data/out/val/（20 张图 + 标签）
    ds-split sample_data/merged sample_data/out2 --val 0.1 --seed 7

安全规则：
    - 只复制，不移动；文件名保持原名，方便查到每张图的来源。
    - 只要 out/train 或 out/val 有一个已经存在，就一张都不复制，直接报错退出（退出码 1）。
      否则换了种子再输出到同一个目录，旧文件留在那里，同一张图可能同时出现在 train 和 val 里。
"""
import argparse
import random
import shutil
import sys
from pathlib import Path

def main():
    # ---------- 1. 读命令行参数 ----------
    parser = argparse.ArgumentParser(description="分割数据集")
    parser.add_argument("folder",help="数据文件夹")
    parser.add_argument("out",help="输出文件夹")
    parser.add_argument("--seed",type=int,default=42,help="随机种子编码")
    parser.add_argument("--val",type=float,default=0.2,help="验证集占比")
    args = parser.parse_args()

    data_folder = Path(args.folder)

    # ---------- 2. 找出所有图片，排序后用固定种子打乱 ----------
    files = sorted(list(data_folder.glob("*.jpg")) + list(data_folder.glob("*.png")) )
    random_obj = random.Random(args.seed)     # 自己的随机数生成器：种子相同，打乱结果就相同
    random_obj.shuffle(files)                 # 原地打乱 files 本身，返回 None，不要写 files = ...shuffle(...)

    val_count = int(args.val * len(files))    # int 直接截掉小数：100 * 0.2 → 20

    val_files = files[:val_count]             # 前 val_count 张
    train_files = files[val_count:]           # 剩下的


    # 每个元素是一个元组 (子文件夹名, 文件列表)，for 的时候拆成两个变量
    splits = [("train", train_files), ("val",val_files)]

    # ---------- 3. 先全部检查，一个文件都不动 ----------
    # 必须是单独的循环、放在复制前面：如果写进复制循环里，会先复制完 train 才查到 val 已存在，
    # sys.exit 只能停下来，撤销不了已经复制的 train，会留下做了一半的输出
    for split_name, split_files in splits:
        split_dir = Path(args.out) / split_name
        if split_dir.exists():
            sys.exit(f"目录{split_dir}已存在")

    # ---------- 4. 复制 ----------
    # 外层转 2 圈（train、val），内层每圈转这一份的张数，每张图正好处理一次
    for split_name, split_files in splits:
        split_dir = Path(args.out) / split_name
        # 必须先建好文件夹：copy2 的目标不存在时，会把它当成新文件名，
        # 结果所有图依次写进同一个叫 train 的文件，而且不报错
        split_dir.mkdir(parents=True,exist_ok=True)
        label_count = 0          # 放在外层里、内层外：train 和 val 各自从 0 开始数
        for f in split_files:
            label = f.with_suffix(".txt")      # 源文件夹里同名 .txt 的路径，不是标签内容；文件不一定存在
            shutil.copy2(f, split_dir)         # 目标是已存在的文件夹：复制到里面，文件名不变
            if label.exists():                 # 有的图没有标注，没有 .txt 就只复制图片
                shutil.copy2(label, split_dir / label.name)
                label_count += 1
        print(f"{split_name}{len(split_files)}张(带标签{label_count}张)\n")

# 直接运行（python dstool/split.py ...）时才调用 main；
# 被 import 时（ds-split 命令就是先 import 再调用 main）这里不执行
if __name__ == "__main__":
    main()
