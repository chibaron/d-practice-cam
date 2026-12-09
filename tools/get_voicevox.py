"""同梱する VOICEVOX CORE の部品を voicevox/ に取る（Git の管理外。日本語版の zip に入れる）。

    python tools/get_voicevox.py

VOICEVOX の公式ダウンローダー（voicevox_core の Releases）を取って動かし、
  voicevox/onnxruntime/   VOICEVOX ONNX Runtime（TERMS.txt）
  voicevox/dict/          Open JTalk の辞書（COPYING）
  voicevox/models/        四国めたんの入った音声モデル 0.vvm だけ（TERMS.txt、README.txt）
を入れる（約170MB）。ダウンローダーが「VOICEVOX 音声モデル 利用規約」と「VOICEVOX ONNX Runtime 利用規約」を
見せて同意を求めるので、読んで y を入力する。Python の部分（voicevox_core の wheel）は requirements.txt で入れる。
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "voicevox")
CORE_VERSION = "0.17.1"         # requirements.txt の voicevox_core と同じ
MODELS_VERSION = "0.17.1"
ONNXRUNTIME_VERSION = "1.17.3"
DOWNLOADER = f"https://github.com/VOICEVOX/voicevox_core/releases/download/{CORE_VERSION}/download-windows-x64.exe"


def main():
    if os.path.exists(OUT):
        sys.exit(f"{OUT} がもうあります。取り直すときは消してから実行してください。")
    with tempfile.TemporaryDirectory() as d:
        exe = os.path.join(d, "download.exe")
        print("ダウンローダーを取ります:", DOWNLOADER)
        urllib.request.urlretrieve(DOWNLOADER, exe)
        tmp_out = os.path.join(d, "voicevox")
        # 利用規約の同意はユーザーがダウンローダーの画面で入力する
        r = subprocess.run([exe, "--only", "onnxruntime", "dict", "models",
                            "--models-pattern", "0.vvm", "--models-version", MODELS_VERSION,
                            "--onnxruntime-version", ONNXRUNTIME_VERSION, "-o", tmp_out], cwd=d)
        if r.returncode != 0:
            sys.exit("ダウンロードできませんでした（利用規約に同意しなかったときも、ここで終わります）。")
        for top, _, files in os.walk(tmp_out):
            for fn in files:
                if fn.lower().endswith(".lib"):     # C/C++ 用のファイル。使わない
                    os.remove(os.path.join(top, fn))
        shutil.copytree(tmp_out, OUT)
    print("できました:", OUT)


if __name__ == "__main__":
    main()
