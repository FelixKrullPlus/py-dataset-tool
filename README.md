# py-dataset-tool

[![CI](https://github.com/FelixKrullPlus/py-dataset-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/FelixKrullPlus/py-dataset-tool/actions/workflows/ci.yml)

Small command-line tools for preparing YOLO-style image datasets:

| Command | What it does |
|---|---|
| `ds-rename` | Merge frames from different recordings: copy images + labels to unique `<prefix>_<6-digit index>` names |
| `ds-stats` | Report image sizes, unreadable images, missing/empty labels and boxes per class |
| `ds-extract` | Sample every Nth frame from a video and skip near-duplicate frames |
| `ds-split` | Split images + labels into `train/` and `val/` with a fixed random seed |

None of the tools move, delete or overwrite files: they only copy, and they check every target before copying anything. If a target already exists they exit with status 1 and leave the output untouched.

Built step by step as part of a learning plan.

## Usage

The examples use the fake data from `scripts/make_sample_data.py` (see [Install](#install)). Output messages are in Chinese.

### ds-rename

Frames exported from different rosbags are all called `frame_000000.png`, `frame_000001.png`, ... and overwrite each other when merged. `ds-rename` copies images and their `.txt` labels to `<prefix>_<6-digit index>` names. The prefix defaults to the source folder name.

```bash
ds-rename sample_data/raw/bag_a sample_data/merged     # bag_a_000000.png + bag_a_000000.txt ...
ds-rename sample_data/raw/bag_b sample_data/merged     # bag_b_000000.jpg ...
# same prefix for both batches: offset the second one
ds-rename sample_data/raw/bag_b out --prefix sim --start 60
```

Images without a label are copied alone.

### ds-stats

Check the data before training: are image sizes consistent, are classes balanced, how many images were never labelled.

```console
$ ds-stats sample_data/merged --classes sample_data/classes.txt

总计张数:100
无法正常读取张数:0
没有标签的图片张数:10
空标签张数:26

图片尺寸及对应数量：
640x480 73
1280x720 27
框总数:122

car 31
person 36
drone 55
```

- **No `.txt`** (没有标签) means the image was never labelled: label it or drop it.
- **Empty `.txt`** (空标签) means it was labelled and contains no objects: a normal negative sample.
- `--classes` is a file with one class name per line (line 0 = class 0). Without it, class ids are printed.

### ds-extract

Takes every `--every` frames (default 10) from a video. It then skips a frame if its mean absolute difference from the **last saved** frame is at most `--thresh` (default 1.0, in 0–255 brightness levels). Hovering segments are dropped this way. Files are named after the real frame index: `frame_000000.jpg`, `frame_000010.jpg`, ...

```console
$ ds-extract sample_data/flight.mp4 sample_data/frames
共读取600帧，保存28张,因重复跳过32张
```

### ds-split

Sorts the images, shuffles them with `random.Random(--seed)` (default 42) and copies `--val` of them (default 0.2) to `out/val/`, the rest to `out/train/`. File names are kept, and labels follow their images.

```console
$ ds-split sample_data/merged sample_data/out
train80张(带标签71张)

val20张(带标签19张)
```

The same seed gives the same split on any machine. Sorting first matters because `glob` order depends on the file system. A fixed split keeps validation images out of training across runs, and lets results from different runs be compared.

If `out/train` or `out/val` already exists, nothing is copied. Otherwise a run with a different seed could leave old files behind, and the same image could end up in both sets.

## Install

Tested on Ubuntu 20.04, Python 3.8, numpy 1.24, opencv-python-headless 5.1.

```bash
git clone https://github.com/FelixKrullPlus/py-dataset-tool.git
cd py-dataset-tool
python3 -m venv .venv
.venv/bin/pip install -U pip "setuptools>=64"   # a new venv's pip/setuptools are too old for pyproject.toml
.venv/bin/pip install -e .                  # editable: code changes take effect without reinstalling
.venv/bin/python scripts/make_sample_data.py   # optional: fake data in sample_data/
```

This puts `ds-rename`, `ds-stats`, `ds-extract` and `ds-split` in `.venv/bin/`. To call them by name, either activate the venv in the current shell:

```bash
source .venv/bin/activate     # undo with: deactivate
```

or link them into a folder that is already on your `PATH`, so they work in every shell without activating:

```bash
for c in rename stats extract split; do
    ln -s "$PWD/.venv/bin/ds-$c" ~/.local/bin/ds-$c
done
```

The links keep working after code changes. They break if the project folder is moved.

## Known issues
- Only `.jpg` and `.png` directly inside the input folder are read (no subfolders).
- `ds-extract` always saves `.jpg`, and `--thresh` is compared against the last saved frame only.
- No automated tests yet.
