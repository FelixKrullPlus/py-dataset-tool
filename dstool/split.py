import argparse
import random
import shutil
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="分割数据集")
    parser.add_argument("folder",help="数据文件夹")
    parser.add_argument("out",help="输出文件夹")
    parser.add_argument("--seed",type=int,default=42,help="随机种子编码")
    parser.add_argument("--val",type=float,default=0.2,help="验证集占比")
    args = parser.parse_args()

    data_folder = Path(args.folder)

    # ---------- 2. 找出所有图片 ----------
    files = sorted(list(data_folder.glob("*.jpg")) + list(data_folder.glob("*.png")) )
    random_obj = random.Random(args.seed)
    random_obj.shuffle(files)

    val_count = int(args.val * len(files))

    val_files = files[:val_count]
    train_files = files[val_count:]


    splits = [("train", train_files), ("val",val_files)]
    for split_name, split_files in splits:
        split_dir = Path(args.out) / split_name
        if split_dir.exists():
            sys.exit(f"目录{split_dir}已存在")

    for split_name, split_files in splits:
        split_dir = Path(args.out) / split_name
        split_dir.mkdir(parents=True,exist_ok=True)
        label_count = 0
        for f in split_files:
            label = f.with_suffix(".txt")
            shutil.copy2(f, split_dir)
            if label.exists():
                shutil.copy2(label, split_dir / label.name)
                label_count += 1
        print(f"{split_name}{len(split_files)}张(带标签{label_count}张)\n")

if __name__ == "__main__":
    main()
