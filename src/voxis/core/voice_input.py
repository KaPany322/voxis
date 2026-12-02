"""Offline microphone input using a locally stored Vosk model."""

import json
import queue
from collections.abc import Iterator
from pathlib import Path

from voxis.config.load_config import VoiceConfig

def listen(voice_config: VoiceConfig) -> Iterator[str]:
    """Yield one command after each offline "Hey Voxis" wake phrase."""
    import sounddevice as sd
    from vosk import KaldiRecognizer, Model

    audio_queue: queue.Queue[bytes] = queue.Queue()
    model = Model(str(voice_config.stt_model_path))
    recognizer = KaldiRecognizer(model, 16_000)
    device = int(voice_config.device) if voice_config.device is not None and voice_config.device.isdecimal() else None
    wake_phrase = voice_config.wake_phrase

    def on_audio(indata: bytes, frames: int, timing: object, status: object) -> None:
        if status:
            print(f"Microphone: {status}")
        audio_queue.put(bytes(indata))

    while True:
        with sd.RawInputStream(
            samplerate=16_000,
            blocksize=8_000,
            dtype="int16",
            channels=1,
            device=device,
            callback=on_audio,
        ):
            phrase = ""
            while not phrase:
                audio = audio_queue.get()
                if recognizer.AcceptWaveform(audio):
                    phrase = json.loads(recognizer.Result()).get("text", "")

        if wake_phrase and wake_phrase in phrase.split()[0]:
            yield " ".join(phrase.split()[1:])
