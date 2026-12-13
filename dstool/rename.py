import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description="rename files in src and copy in to dst folder")
parser.add_argument("src",help="src folder")
parser.add_argument("dst",help="destination folder")
parser.add_argument('--prefix',help="prefix of new file, default = src")
parser.add_argument('--start',type=int,default=0,help="first number")
args = parser.parse_args()
print(args)