from service.asr.recognizer import transcribe_from_pcm


class ASRWebSocketHandler:
    def __init__(self):
        self._buffer = bytearray()

    def process_chunk(self, pcm_chunk: bytes) -> str:
        self._buffer.extend(pcm_chunk)
        return transcribe_from_pcm(bytes(self._buffer))

    def reset(self):
        self._buffer = bytearray()
