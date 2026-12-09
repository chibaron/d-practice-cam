"""同梱の VOICEVOX CORE（日本語版の exe の隣の voicevox/）で、名前を読んだ wav を作る。

この PC で VOICEVOX が起動していないときに、パイロットの名前.wav を Windows の声ではなく VOICEVOX の声
（sound/voice と同じ四国めたん）で作るためのもの。voicevox/ は tools/get_voicevox.py で取る（Git の管理外）:

    voicevox/onnxruntime/lib/voicevox_onnxruntime.dll   VOICEVOX ONNX Runtime（TERMS.txt）
    voicevox/dict/open_jtalk_dic_utf_8-1.11/            Open JTalk の辞書（COPYING）
    voicevox/models/vvms/0.vvm                          四国めたんの入った音声モデル（models/TERMS.txt）

読み込みに1〜2秒かかり、メモリも使うので、使うときに読み込み、作り終えたら close() で手放す。
名前.wav を作るスレッド（sound.SoundPlayer._gen_run）からだけ呼ぶ。
"""
from __future__ import annotations

import glob
import logging
import os

log = logging.getLogger(__name__)
# voicevox_core は読み込みのたびに GPU の確認などを日本語でログに出す。ログは英語だけにするので、警告より下は出さない
logging.getLogger("voicevox_core").setLevel(logging.WARNING)

ORT_DLL = os.path.join("onnxruntime", "lib", "voicevox_onnxruntime.dll")
DICT_GLOB = os.path.join("dict", "open_jtalk_dic_utf_8-*")
VVM = os.path.join("models", "vvms", "0.vvm")

_syn = None             # 読み込んだ Synthesizer
_warned = False         # 使えない理由は1回だけログに出す


def _dict_dir(base: str) -> str | None:
    found = sorted(d for d in glob.glob(os.path.join(base, DICT_GLOB)) if os.path.isdir(d))
    return found[-1] if found else None


def available(base: str) -> bool:
    """base（voicevox/）に必要なファイルがそろっているか。"""
    return bool(base) and os.path.isfile(os.path.join(base, ORT_DLL)) \
        and os.path.isfile(os.path.join(base, VVM)) and _dict_dir(base) is not None


def _load(base: str):
    global _syn
    if _syn is None:
        from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
        ort = Onnxruntime.load_once(filename=os.path.join(base, ORT_DLL))
        syn = Synthesizer(ort, OpenJtalk(_dict_dir(base)))
        with VoiceModelFile.open(os.path.join(base, VVM)) as m:
            syn.load_voice_model(m)
        _syn = syn
        log.info("Loaded the bundled VOICEVOX CORE")
    return _syn


def synth(base: str, text: str, speaker: int, speed: float) -> bytes | None:
    """text を読んだ wav（16bit モノラル 24kHz。sound/voice と同じ形式）のバイト列。使えなければ None。"""
    global _warned
    if not available(base):
        return None                 # 英語版・voicevox/ を入れていない（ふつうのこと。ログには出さない）
    try:
        syn = _load(base)
        q = syn.create_audio_query(text, speaker)
        q.speed_scale = speed
        q.output_sampling_rate = 24000
        q.output_stereo = False
        data = syn.synthesis(q, speaker)
    except Exception as e:          # voicevox_core が入っていない・ファイルが壊れているなど
        if not _warned:
            log.warning("Cannot use the bundled VOICEVOX CORE: %s", e)
            _warned = True
        close()
        return None
    return data if data[:4] == b"RIFF" else None


def close() -> None:
    """読み込んだ音声モデルを手放す（次に使うときに読み込み直す）。"""
    global _syn
    if _syn is not None:
        try:
            _syn.close()
        except Exception:
            pass
        _syn = None
