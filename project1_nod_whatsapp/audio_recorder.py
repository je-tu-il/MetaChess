"""
Enregistreur audio avec détection de silence (VAD).
Enregistre le flux micro des Ray-Ban Meta jusqu'à ce que l'utilisateur s'arrête de parler.
"""

import time
import wave
import os

class AudioRecorder:
    def __init__(self, sample_rate=16000, silence_timeout=1.5, silence_threshold=500):
        self.sample_rate = sample_rate
        self.silence_timeout = silence_timeout
        self.silence_threshold = silence_threshold

    def record_until_silence(self, output_path="speech.wav", max_duration=30) -> str:
        """
        Enregistre l'audio depuis le microphone actif (ex: micro Bluetooth Ray-Ban Meta).
        S'arrête automatiquement après `silence_timeout` secondes de silence.
        """
        try:
            import pyaudio
        except ImportError:
            print("[Audio] pyaudio non installé. Création d'un enregistrement factice pour test.")
            return self._create_dummy_wav(output_path)

        p = pyaudio.PyAudio()
        stream = p.open(format=pyaudio.paInt16,
                        channels=1,
                        rate=self.sample_rate,
                        input=True,
                        frames_per_buffer=1024)

        print("[Audio] Enregistrement en cours... Parlez dans les lunettes.")
        frames = []
        silence_start = None
        has_spoken = False
        start_time = time.time()

        while True:
            data = stream.read(1024, exception_on_overflow=False)
            frames.append(data)

            # Calcul de l'amplitude moyenne (RMS)
            import audioop
            rms = audioop.rms(data, 2)

            if rms > self.silence_threshold:
                has_spoken = True
                silence_start = None
            else:
                if has_spoken and silence_start is None:
                    silence_start = time.time()

            # Arrêt après silence prolongé
            if silence_start and (time.time() - silence_start > self.silence_timeout):
                print("[Audio] Silence détecté, fin de l'enregistrement.")
                break

            # Arrêt sécurité durée max
            if time.time() - start_time > max_duration:
                print("[Audio] Durée max atteinte.")
                break

        stream.stop_stream()
        stream.close()
        p.terminate()

        # Sauvegarde en fichier WAV
        with wave.open(output_path, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
            wf.setframerate(self.sample_rate)
            wf.writeframes(b''.join(frames))

        return output_path

    def _create_dummy_wav(self, output_path):
        # WAV vide/silencieux pour test sans PyAudio
        with wave.open(output_path, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(b'\x00' * (self.sample_rate * 2))
        return output_path
