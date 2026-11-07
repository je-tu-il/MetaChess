"""
Boucle principale du Projet 1 :
Détection du hochement de tête -> Enregistrement vocal -> Transcription Whisper -> Envoi WhatsApp
"""

import time
import os
from nod_detector import HeadNodDetector
from audio_recorder import AudioRecorder
from transcriber import Transcriber
from whatsapp_sender import WhatsAppSender

def play_audio_feedback(message: str):
    """Notification audio dans les lunettes."""
    print(f"[Feedback Lunettes] >> {message}")
    try:
        import winsound
        winsound.Beep(1000, 200)  # Bip court
    except Exception:
        pass

def run_project1():
    print("==================================================")
    print(" Ray-Ban Meta : Projet 1 (Hochement -> WhatsApp) ")
    print("==================================================")

    detector = HeadNodDetector(pitch_threshold=2.2, time_window_sec=0.7)
    recorder = AudioRecorder(silence_timeout=1.5)
    transcriber = Transcriber()
    sender = WhatsAppSender(method="callmebot")

    print("[Ready] En attente d'un hochement de tête franc...")

    # Simulation ou écoute de flux IMU
    # Dans une app native Android/iOS (MWDAT), l'événement arrive via le listener IMU.
    # Ici, nous fournissons la routine de déclenchement :
    def on_nod_detected():
        play_audio_feedback("Hochement détecté. Enregistrement en cours...")
        audio_file = recorder.record_until_silence("temp_note.wav")

        play_audio_feedback("Transcription en cours...")
        text = transcriber.transcribe(audio_file)

        if text:
            print(f"[Note] Contenu à envoyer : {text}")
            success = sender.send_to_self(f"📝 Note Ray-Ban Meta :\n{text}")
            if success:
                play_audio_feedback("Message envoyé sur WhatsApp avec succès !")
            else:
                play_audio_feedback("Échec de l'envoi WhatsApp.")
        else:
            play_audio_feedback("Aucune parole détectée.")

    # Exemple de test interactif en console :
    # Appuyer sur Entrée pour simuler le hochement de tête
    print("[Test] Appuyez sur ENTRÉE pour simuler un hochement de tête (ou injectez les données IMU)...")
    try:
        while True:
            cmd = input()
            on_nod_detected()
            print("\n[Ready] Prêt pour le prochain hochement...")
    except KeyboardInterrupt:
        print("\nArrêt du programme.")

if __name__ == "__main__":
    run_project1()
