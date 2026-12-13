# py-dataset-tool

Small command-line tools for preparing YOLO-style image datasets: rename/merge frames exported from different recordings, report image sizes and class counts, sample frames from video, and split train/val with a fixed seed.

> Work in progress — part of a learning plan. Done: `rename`, image-size stats. In progress: class stats. Planned: frame sampling and dedup, train/val split, packaging as a CLI.

## Environment
- Ubuntu 20.04, Python 3.8
- numpy 1.24, opencv-python-headless

```bash
python3 -m venv .venv
.venv/bin/pip install numpy opencv-python-headless
.venv/bin/python scripts/make_sample_data.py   # fake data in sample_data/
```

## Usage

**rename** — copy images and their `.txt` labels to `<prefix>_<6-digit index>` names. It never moves or overwrites: if any target already exists, nothing is copied and it exits with status 1.

```bash
.venv/bin/python dstool/rename.py sample_data/raw/bag_a sample_data/merged
.venv/bin/python dstool/rename.py sample_data/raw/bag_b sample_data/merged
# sim_000000 ... sim_000099: same prefix, so offset the second batch
.venv/bin/python dstool/rename.py sample_data/raw/bag_b out --prefix sim --start 60
```

**stats** — image count, unreadable images, and size distribution.

```bash
$ .venv/bin/python dstool/stats.py sample_data/raw/bag_b
总计40张，0张无法正常读取
1280x720 27
640x480 13
```

## Known issues
- Scripts are run as files for now; packaging as a `dstool` command comes later.
- `stats` does not read labels yet.
