"""
Transcription vocale (Speech-to-Text).
Convertit le fichier audio WAV issu des Ray-Ban Meta en texte via Whisper (Local ou API).
"""

import os
import requests

class Transcriber:
    def __init__(self, use_api: bool = True, api_key: str = None):
        self.use_api = use_api
        self.api_key = api_key or os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY")

    def transcribe(self, wav_path: str, language: str = "fr") -> str:
        if not os.path.isfile(wav_path):
            return ""

        # Option 1 : API Groq / OpenAI (recommandé pour latence < 500 ms)
        if self.use_api and self.api_key:
            # Essai Groq Whisper (ultra-rapide)
            groq_key = os.getenv("GROQ_API_KEY")
            if groq_key:
                try:
                    with open(wav_path, "rb") as f:
                        res = requests.post(
                            "https://api.groq.com/openai/v1/audio/transcriptions",
                            headers={"Authorization": f"Bearer {groq_key}"},
                            files={"file": (os.path.basename(wav_path), f, "audio/wav")},
                            data={"model": "whisper-large-v3-turbo", "language": language},
                            timeout=10
                        )
                    if res.status_code == 200:
                        text = res.json().get("text", "").strip()
                        print(f"[Transcription Groq] : \"{text}\"")
                        return text
                except Exception as e:
                    print(f"[Transcription] Erreur Groq : {e}")

            # Essai OpenAI Whisper
            openai_key = os.getenv("OPENAI_API_KEY")
            if openai_key:
                try:
                    with open(wav_path, "rb") as f:
                        res = requests.post(
                            "https://api.openai.com/v1/audio/transcriptions",
                            headers={"Authorization": f"Bearer {openai_key}"},
                            files={"file": (os.path.basename(wav_path), f, "audio/wav")},
                            data={"model": "whisper-1", "language": language},
                            timeout=10
                        )
                    if res.status_code == 200:
                        text = res.json().get("text", "").strip()
                        print(f"[Transcription OpenAI] : \"{text}\"")
                        return text
                except Exception as e:
                    print(f"[Transcription] Erreur OpenAI : {e}")

        # Option 2 : faster-whisper local si installé
        try:
            from faster_whisper import WhisperModel
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(wav_path, language=language)
            text = " ".join([segment.text for segment in segments]).strip()
            print(f"[Transcription Local] : \"{text}\"")
            return text
        except Exception:
            pass

        return "Note vocale enregistrée depuis les Ray-Ban Meta."
