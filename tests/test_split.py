"""ds-split 的测试：同一个种子划分结果不变，train 和 val 不重叠。

split 不读图片内容，只复制文件，所以测试里用空文件假装是图片，不需要 OpenCV。
"""

import sys

import pytest

from dstool import split


def make_dataset(folder, n):
    """在 folder 里造 n 张假图片（空文件）和对应的标签，返回 folder。"""
    folder.mkdir()
    for i in range(n):
        (folder / f"img_{i:03d}.jpg").touch()
        (folder / f"img_{i:03d}.txt").write_text("0 0.5 0.5 0.1 0.1\n")
    return folder


def run_split(monkeypatch, src, out, seed=42):
    """相当于在终端里运行 ds-split src out --seed seed。

    main() 从 sys.argv 读参数，所以先用 monkeypatch 把 sys.argv 换掉，
    测试结束后 pytest 会自动换回来。
    """
    argv = ["ds-split", str(src), str(out), "--seed", str(seed)]
    monkeypatch.setattr(sys, "argv", argv)
    split.main()


def names(folder):
    """folder 里所有图片的文件名，放进 set（集合）。"""
    return {p.name for p in folder.glob("*.jpg")}


def test_train_and_val_do_not_overlap(tmp_path, monkeypatch):
    src = make_dataset(tmp_path / "data", 50)
    out = tmp_path / "out"

    run_split(monkeypatch, src, out)

    train = names(out / "train")
    val = names(out / "val")
    assert train & val == set()  # 没有同一张图（否则就是数据泄漏）
    assert train | val == names(src)  # 合起来正好是原来那 50 张，一张不少


def test_same_seed_divide_same_outcome_in_two_runs(tmp_path, monkeypatch):
    src = make_dataset(tmp_path / "data", 50)
    out1 = tmp_path / "out1"
    out2 = tmp_path / "out2"

    run_split(monkeypatch, src, out1)
    run_split(monkeypatch, src, out2)

    val1 = names(out1 / "val")
    val2 = names(out2 / "val")
    assert val1 == val2


def test_while_outdir_exits_split_exits_none_file_copied(tmp_path, monkeypatch):
    src = make_dataset(tmp_path / "data", 50)
    out = tmp_path / "out"
    (out / "train").mkdir(parents=True)

    with pytest.raises(SystemExit):
        run_split(monkeypatch, src, out)
    assert not (out / "val").exists()
