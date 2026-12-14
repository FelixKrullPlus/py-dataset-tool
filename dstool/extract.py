"""从视频里每隔 N 帧抽一张图，并跳过和上一张保存的图几乎一样的帧。

为什么需要：无人机视频 30 fps，600 帧全部标注太累；悬停时画面几乎不变，标了也没用。
先每 N 帧取一张（--every），再用 MAE 去重（--thresh），只留下画面真正变了的图。

用法：
    ds-extract sample_data/flight.mp4 sample_data/frames
    → 共读取600帧，保存28张,因重复跳过32张
    ds-extract sample_data/flight.mp4 sample_data/frames --every 5 --thresh 2.0

去重怎么判断：
    MAE = 两帧逐像素相减、取绝对值、再求平均，表示“平均每个像素差几个亮度级”。
    和上一张**保存的**帧比，而不是上一张读到的帧：飞得很慢时相邻帧每次只差一点点，
    和上一张读到的帧比会一直判成重复，整段都被丢掉。
"""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np


def main():
    # ---------- 1. 读命令行参数 ----------
    parser = argparse.ArgumentParser(description="抽帧去重")
    parser.add_argument("video", help="视频路径")
    parser.add_argument("out", help="输出文件夹")
    parser.add_argument("--every", type=int, default=10, help="隔多少帧抽一次")
    # 用 MAE（每个像素平均相差几个灰度级，0～255）而不是 MSE：
    # 和灰度级同单位，阈值好理解。
    # 默认 1.0 是在 sample_data/flight.mp4（脚本生成的视频）上测的：
    # 0.5～2.0 结果相同（存 28 跳 32），5.0 起会误删真变化的帧。
    # 没在真实相机视频上验证过：传感器噪声本身可能就有 1～3 级，
    # 那时 1.0 偏小、去重失效，需要调大。
    parser.add_argument(
        "--thresh", type=float, default=1.0, help="MAE方法下判断帧重复的阈值"
    )
    args = parser.parse_args()

    # 打开视频。路径写错时这里不报错，之后第一次 read() 就返回 False，结果是“共读取0帧”
    cap = cv.VideoCapture(args.video)
    Path(args.out).mkdir(parents=True, exist_ok=True)  # mkdir 返回 None，不要赋值给变量

    count = 0  # 读到了几帧
    # 实际写成功几张（imwrite 返回 True 才加 1：是数出来的，不是算出来的）
    saved_count = 0
    skipped_count = 0  # 因为和上一张保存的太像而跳过几张
    lastsaved = None  # 上一张保存的帧（int16 数组）；还没保存过时是 None

    # ---------- 2. 逐帧读取 ----------
    # while True 自己不会停，唯一出口是下面的 break
    while True:
        # 返回两个值：(bool, (高, 宽, 3) 的 uint8 数组)；读完了是 (False, None)
        ok, frame = cap.read()
        if not ok:
            break  # break 之后 frame 是 None，不能再用
        count += 1
        # 每 every 帧取一张。count 从 1 开始数，
        # 用 count-1 得到 0 起的帧号：0、10、…、590
        # 括号不能省：% 比 - 优先级高，count-1%n 会算成 count-(1%n)
        if (count - 1) % (args.every) == 0:
            # uint8 只能存 0～255，相减会回绕（10-20 → 246），先转成能存负数的 int16
            frame_astype = frame.astype(np.int16)
            # 第一张直接保存；之后和上一张保存的帧算 MAE，大于阈值才算“画面变了”
            # 判断 None 必须用 is None：lastsaved 是数组时，
            # == None 会逐元素比较，配合 or 报 ValueError
            if (
                lastsaved is None
                or np.abs(frame_astype - lastsaved).mean() > args.thresh
            ):
                # 用视频里的真实帧号命名，方便回视频里找
                filename = f"frame_{count - 1:06d}.jpg"
                filepath = Path(args.out) / filename
                # imwrite 失败时不报错，只返回 False，所以要检查返回值
                # 直接传 Path 需要较新的 OpenCV；老版本只收字符串，要写 str(filepath)
                if cv.imwrite(filepath, frame):
                    saved_count += 1
                    lastsaved = frame_astype
            else:
                skipped_count += 1

    # ---------- 3. 打印结果 ----------
    print(f"共读取{count}帧，保存{saved_count}张,因重复跳过{skipped_count}张")


# 直接运行（python dstool/extract.py ...）时才调用 main；
# 被 import 时（ds-extract 命令就是先 import 再调用 main）这里不执行
if __name__ == "__main__":
    main()
