import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser(description="rename files in src and copy in to dst folder")
parser.add_argument("src",help="src folder")
parser.add_argument("dst",help="destination folder")
parser.add_argument('--prefix',help="prefix of new file, default = src")
parser.add_argument('--start',type=int,default=0,help="first index number in new files")
args = parser.parse_args()

src_folder = Path(args.src)

if args.prefix is None:
    args.prefix = src_folder.name

files = sorted(list(src_folder.glob("*" + ".jpg")) + list(src_folder.glob("*" + ".png")) )
Path(args.dst).mkdir(parents=True, exist_ok=True)
for i, f in enumerate(files, start=args.start):
    label = f.with_suffix(".txt")
    new_name = f"{args.prefix}_{i:06d}{f.suffix}"
    new_path = Path(args.dst) / new_name
    shutil.copy2(f, new_path)
    if label.exists():
        shutil.copy2(label, new_path.with_suffix('.txt'))
    print(f"{f} -> {new_path}  标签：{label.exists()}")
