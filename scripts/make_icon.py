"""生成简约现代风格的迷宫应用图标（assets/maze.ico 与 assets/maze_icon.png）。

设计风格：
- 深石墨黑大圆角底板（#18181B ~ #27272A 微妙渐变），在浅色/深色 Windows 桌面与任务栏均清晰锐利；
- 纯白圆头极简几何迷宫线条；
- 左上翠绿起点与右下珊瑚红终点，与程序内迷宫配色完全呼应。
"""
from __future__ import annotations

import os
from pathlib import Path
import struct

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QBuffer, QIODevice, QLineF, QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QImage, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)


def render_icon_image(size: int) -> QImage:
    """按指定像素尺寸抗锯齿矢量渲染极简迷宫图标。"""
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)

    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.scale(size / 256.0, size / 256.0)

    # 1. 大圆角石墨黑底板（带柔和垂直微渐变）
    card = QRectF(14.0, 14.0, 228.0, 228.0)
    bg_grad = QLinearGradient(128.0, 14.0, 128.0, 242.0)
    bg_grad.setColorAt(0.0, QColor("#27272A"))
    bg_grad.setColorAt(1.0, QColor("#141417"))
    p.setPen(QPen(QColor(255, 255, 255, 26), 2.5))
    p.setBrush(QBrush(bg_grad))
    p.drawRoundedRect(card, 52.0, 52.0)

    # 2. 极简几何迷宫外框与内部折线（3×3 清晰网格比例）
    wall_pen = QPen(QColor("#F4F4F5"), 15.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(wall_pen)
    p.setBrush(Qt.NoBrush)

    # 坐标系：56 -> 104 -> 152 -> 200（每格 48px，居中对称，绿点到红点构成完整连通的 S 型迷宫）
    lines = [
        (56.0, 56.0, 200.0, 56.0),
        (200.0, 56.0, 200.0, 200.0),
        (200.0, 200.0, 56.0, 200.0),
        (56.0, 200.0, 56.0, 56.0),
        # 两条错位极简隔墙：上横墙右侧留口，下横墙左侧留口，形成清晰的 S 型连通通道
        (56.0, 104.0, 152.0, 104.0),
        (104.0, 152.0, 200.0, 152.0),
    ]
    for x1, y1, x2, y2 in lines:
        p.drawLine(QLineF(x1, y1, x2, y2))

    # 3. 起点（左上翠绿圆点）与终点（右下珊瑚红圆点）
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor("#22C55E")))
    p.drawEllipse(QPointF(80.0, 80.0), 13.0, 13.0)

    p.setBrush(QBrush(QColor("#EF4444")))
    p.drawEllipse(QPointF(176.0, 176.0), 13.0, 13.0)

    p.end()
    return img


def _image_to_png_bytes(img: QImage) -> bytes:
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return bytes(buf.data())


def write_ico(path: Path, sizes: tuple[int, ...] = ICO_SIZES) -> None:
    """将多尺寸 PNG 帧打包为标准 Windows .ico 文件。"""
    frames = [(s, _image_to_png_bytes(render_icon_image(s))) for s in sizes]
    header = struct.pack("<HHH", 0, 1, len(frames))
    offset = 6 + 16 * len(frames)
    entries = []
    payloads = []
    for s, data in frames:
        dim = 0 if s >= 256 else s
        entries.append(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset))
        payloads.append(data)
        offset += len(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + b"".join(entries) + b"".join(payloads))


def main() -> None:
    _app = QApplication.instance() or QApplication([])
    ASSETS.mkdir(parents=True, exist_ok=True)
    ico_path = ASSETS / "maze.ico"
    png_path = ASSETS / "maze_icon.png"
    write_ico(ico_path)
    render_icon_image(256).save(str(png_path), "PNG")
    print(f"Generated {ico_path} ({ico_path.stat().st_size} bytes) and {png_path}")


if __name__ == "__main__":
    main()
