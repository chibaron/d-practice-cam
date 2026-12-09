"""日本語のアナウンスの声（sound/voice/ の wav）を VOICEVOX で作る。

    （VOICEVOX を起動しておく）
    python tools/make_voice.py              # sound/voice/ に無い wav だけ作る
    python tools/make_voice.py --force      # 全部作り直す
    python tools/make_voice.py --out tmp/   # 別のフォルダに

声は四国めたん ノーマル（speaker 2）、話速 1.2、16bit モノラル 24kHz（アプリが同梱の VOICEVOX CORE で名前を作るのと同じ。
lap2firebase の createwav.py と同じ作り方）。wav はリポジトリに入れず、公開用の日本語版 zip にだけ入れる。
作った音声を使うときは「VOICEVOX:四国めたん」のクレジットを書く（README と zip の README.txt に書いてある）。

アプリも、日本語版で sound/voice に無い wav があれば、起動したときに同梱の VOICEVOX CORE で作る（app/voice_gen.py）。

作るもの（アプリが使う名前。app.sound.announce_parts。app.voice_gen.voice_items）:
    50.wav〜599.wav     ラップのタイム（0.1秒単位。「5.0」〜「59.9」。60秒以上はアナウンスしない）
    lap1.wav〜lap99.wav 周回数（「1周」）
    total0.wav〜total599.wav  トータル（「35秒」「1分5秒」）
    entry.wav・start.wav・newbest.wav  「エントリー」「スタート」「ベストラップ更新」
    バンド名.wav・バンド名_clear.wav   QR を読んでいない ch の名前（「F1」）と「F1、クリア」（設定画面で選べるバンド全部）
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app import sound                                   # noqa: E402
from app.voice_gen import voice_items, write_wav        # noqa: E402  作るもの（アプリが起動時に作るのと同じ）

# この PC で起動している VOICEVOX のエンジン（HTTP API）
VOICEVOX_URL = "http://127.0.0.1:50021"
VOICEVOX_CHECK_SEC = 1.0        # 起動しているかの確認で待つ秒数
VOICEVOX_TIMEOUT_SEC = 10.0     # 音声を作るのに待つ秒数


def voicevox_synth(text: str) -> bytes | None:
    """この PC で VOICEVOX が起動していれば、text を読んだ wav（16bit モノラル 24kHz。sound/voice と同じ形式）の
    バイト列を返す。起動していない・失敗したら None。"""
    try:
        with urllib.request.urlopen(f"{VOICEVOX_URL}/version", timeout=VOICEVOX_CHECK_SEC):
            pass
    except (OSError, ValueError):
        return None                 # 起動していない
    q = urllib.parse.urlencode({"text": text, "speaker": sound.VOICEVOX_SPEAKER})
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{VOICEVOX_URL}/audio_query?{q}", method="POST"),
                                    timeout=VOICEVOX_TIMEOUT_SEC) as r:
            query = json.loads(r.read())
        query.update(speedScale=sound.VOICEVOX_SPEED, outputSamplingRate=24000, outputStereo=False)
        req = urllib.request.Request(f"{VOICEVOX_URL}/synthesis?speaker={sound.VOICEVOX_SPEAKER}", method="POST",
                                     data=json.dumps(query).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=VOICEVOX_TIMEOUT_SEC) as r:
            data = r.read()
    except (OSError, ValueError) as e:
        print(f"VOICEVOX で作れませんでした: {e}")
        return None
    if data[:4] != b"RIFF":
        print("VOICEVOX が wav を返しませんでした")
        return None
    return data


def make_voice(out: str, force: bool = False, log=print) -> tuple[int, int]:
    """out に wav を作る。(作った数, 作れなかった数)。VOICEVOX が起動していなければ (0, -1)。"""
    if not voicevox_synth("テスト"):
        return 0, -1
    os.makedirs(out, exist_ok=True)
    made = failed = 0
    items = [(f, s) for f, s in voice_items() if force or not os.path.exists(os.path.join(out, f))]
    for i, (fn, text) in enumerate(items):
        data = voicevox_synth(text)
        if not data:
            failed += 1
            log(f"作れませんでした: {fn}（{text}）")
            continue
        write_wav(os.path.join(out, fn), data)
        made += 1
        if made % 100 == 0:
            log(f"{i + 1}/{len(items)}")
    return made, failed


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default=os.path.join(ROOT, "sound", "voice"))
    p.add_argument("--force", action="store_true", help="今ある wav も作り直す")
    args = p.parse_args(argv)
    made, failed = make_voice(args.out, args.force)
    if failed < 0:
        sys.exit(f"VOICEVOX に繋がりません。VOICEVOX を起動してから実行してください（{VOICEVOX_URL}）")
    print(f"{args.out} に {made} 個作りました" + (f"（{failed} 個は作れませんでした）" if failed else ""))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
