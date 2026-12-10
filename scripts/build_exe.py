"""一键将迷宫系统打包为免 Python 环境的 Windows 独立可执行程序（dist/Maze.exe）。

用法：
    python scripts/build_exe.py            # 生成单文件 dist/Maze.exe（拷走单个文件即可运行）
    python scripts/build_exe.py --onedir   # 生成绿色文件夹 dist/Maze/Maze.exe（启动更快、不易被杀软误报）
"""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent

# 排除本项目未用到的庞大 Qt 子模块与测试库，显著减小打包体积并加快启动
EXCLUDES = [
    "pytest",
    "_pytest",
    "unittest",
    "tkinter",
    "PySide6.QtWebEngine",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtQuickWidgets",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.QtMultimedia",
    "PySide6.QtMultimediaWidgets",
    "PySide6.QtNetwork",
    "PySide6.QtSql",
    "PySide6.QtSvg",
    "PySide6.QtPdf",
    "PySide6.QtCharts",
    "PySide6.QtDataVisualization",
    "PySide6.QtOpenGL",
    "PySide6.QtOpenGLWidgets",
    "PySide6.QtBluetooth",
    "PySide6.QtPositioning",
    "PySide6.QtSensors",
    "PySide6.QtWebSockets",
    "PySide6.QtXml",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="使用 PyInstaller 打包迷宫 Qt 可执行程序")
    parser.add_argument(
        "--onedir",
        action="store_true",
        help="打包为绿色文件夹 dist/Maze/（默认打包为单文件 dist/Maze.exe）",
    )
    args = parser.parse_args()

    icon_path = ROOT / "assets" / "maze.ico"
    if not icon_path.exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "make_icon.py")], cwd=str(ROOT), check=True)

    mode_flag = "--onedir" if args.onedir else "--onefile"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        mode_flag,
        "--name",
        "Maze",
        "--icon",
        str(icon_path),
        "--add-data",
        f"{icon_path};assets",
        "--hidden-import",
        "maze.render.qt_view",
    ]
    for mod in EXCLUDES:
        cmd.extend(["--exclude-module", mod])
    cmd.append(str(ROOT / "main.py"))

    print("执行打包命令：", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode == 0:
        out = ROOT / "dist" / ("Maze/Maze.exe" if args.onedir else "Maze.exe")
        size_mb = out.stat().st_size / (1024 * 1024) if out.exists() else 0.0
        print(f"\n打包完成！输出文件：{out} ({size_mb:.1f} MB)")
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
