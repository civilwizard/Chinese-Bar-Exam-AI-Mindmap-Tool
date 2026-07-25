import os

import numpy as np

SAMPLE_RATE = 16000
_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_MODEL_DIR = os.path.join(_PROJECT_DIR, "data", "models", "sensevoice_int8_zh")

_recognizer = None


def _get_recognizer():
    global _recognizer
    if _recognizer is not None:
        return _recognizer

    import sherpa_onnx

    model_path = os.path.join(_MODEL_DIR, "model.int8.onnx")
    tokens_path = os.path.join(_MODEL_DIR, "tokens.txt")

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"ASR model not found: {model_path}")

    _recognizer = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=model_path,
        tokens=tokens_path,
        language="zh",
        use_itn=True,
        num_threads=4,
        provider="cpu",
        debug=False,
    )
    return _recognizer


def transcribe(audio: np.ndarray) -> str:
    """Run ASR on float32 audio array, return recognized text."""
    if len(audio) / SAMPLE_RATE < 0.3:
        return ""
    r = _get_recognizer()
    s = r.create_stream()
    s.accept_waveform(SAMPLE_RATE, audio)
    r.decode_stream(s)
    return s.result.text.strip()


def transcribe_from_pcm(pcm_bytes: bytes) -> str:
    """Convert int16 PCM bytes to float32 and transcribe."""
    if len(pcm_bytes) < 2:
        return ""
    audio = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
    return transcribe(audio)


def preload():
    """Call on app startup to warm the model."""
    _get_recognizer()
