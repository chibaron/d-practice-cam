"""日本語のアナウンスの決まった言葉（sound/voice の wav）を、同梱の VOICEVOX CORE（voicevox/）で作る。

起動したとき、アナウンスが日本語で、voicevox/ があり、sound/voice に無い wav があれば、作り終わるまで
アプリを始めない（main.make_missing_voice。進み具合は settings_dialog.show_voice_progress のウィンドウ）。
この PC で約7分（1個 約0.3秒 × 約1350個）。作った wav は残るので、途中でやめても次の起動で続きから作る。
tools/make_voice.py（起動している VOICEVOX で作る開発用）も voice_items() を使う。
"""
from __future__ import annotations

import logging
import os

from app import sound, voicevox_local

log = logging.getLogger(__name__)

MIN_TENTHS = 50         # 5.0秒より短いラップの wav は作らない（lap2firebase と同じ。無ければ音声合成で読む）


def voice_items() -> list[tuple[str, str]]:
    """(ファイル名, 読ませる文) のリスト。アプリが使う名前（sound.announce_parts）と同じ。
        50.wav〜599.wav     ラップのタイム（0.1秒単位。「5.0」〜「59.9」。60秒以上はアナウンスしない）
        lap1.wav〜lap99.wav 周回数（「1周」）
        total0.wav〜total599.wav  トータル（「35秒」「1分5秒」）
        entry.wav・start.wav・newbest.wav  「エントリー」「スタート」「ベストラップ更新」
        バンド名.wav・バンド名_clear.wav   QR を読んでいない ch の名前（「F1」）と「F1、クリア」（設定画面で選べるバンド全部）
    """
    from app.settings_dialog import BAND_CHOICES
    items = [(f"{t}.wav", f"{t / 10:.1f}") for t in range(MIN_TENTHS, 600)]
    items += [(f"lap{n}.wav", f"{n}周") for n in range(1, 100)]
    items += [(f"total{s}.wav", f"{s // 60}分{s % 60}秒" if s >= 60 else f"{s}秒") for s in range(600)]
    items += [("entry.wav", "エントリー"), ("start.wav", "スタート"), (sound.BEST_WAV, "ベストラップ更新")]
    for band in BAND_CHOICES:
        items += [(f"{band}.wav", band), (f"{band}_clear.wav", f"{band}、クリア")]
    return items


def missing_items(voice_dir: str) -> list[tuple[str, str]]:
    """voice_dir に無い wav。"""
    return [(f, s) for f, s in voice_items() if not os.path.isfile(os.path.join(voice_dir, f))]


def write_wav(path: str, data: bytes) -> None:
    """途中で止まっても壊れた wav が残らないよう、別の名前で書いてから置き換える。"""
    with open(path + ".tmp", "wb") as f:
        f.write(data)
    os.replace(path + ".tmp", path)


def make_items(voice_dir: str, local_dir: str, items, progress=None, stop=None) -> tuple[int, int]:
    """同梱の VOICEVOX CORE で items を voice_dir に作る。(作った数, 作れなかった数)。
    progress(済んだ数, 全部の数) を1個ごとに呼ぶ。stop（threading.Event）が立ったらやめる。
    1個目から作れなければ（voicevox/ が壊れているなど）残りは試さない。"""
    os.makedirs(voice_dir, exist_ok=True)
    made = failed = 0
    try:
        for i, (fn, text) in enumerate(items):
            if stop is not None and stop.is_set():
                break
            data = voicevox_local.synth(local_dir, text, sound.VOICEVOX_SPEAKER, sound.VOICEVOX_SPEED)
            if data:
                write_wav(os.path.join(voice_dir, fn), data)
                made += 1
            else:
                failed += 1
                if not made:
                    log.warning("Cannot make the Japanese voice with the bundled VOICEVOX CORE")
                    break
            if progress:
                progress(i + 1, len(items))
    finally:
        voicevox_local.close()      # 作り終えたらメモリを空ける
    return made, failed
