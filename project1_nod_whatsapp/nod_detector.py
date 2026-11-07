"""
Détecteur de hochement de tête (Head Nod Detection) pour Ray-Ban Meta.
Analyse les données IMU (Accéléromètre et Gyroscope) streamées depuis les lunettes.
"""

import time
from collections import deque

class HeadNodDetector:
    def __init__(self, pitch_threshold: float = 2.5, time_window_sec: float = 0.8):
        """
        pitch_threshold: Déviation minimale en rad/s (gyroscope) ou m/s² (accéléromètre axe Y/Z).
        time_window_sec: Fenêtre temporelle maximale pour un cycle descente-remontée de tête.
        """
        self.pitch_threshold = pitch_threshold
        self.time_window = time_window_sec
        self.history = deque(maxlen=50)
        self.phase = "IDLE"  # IDLE -> PITCH_DOWN -> PITCH_UP -> DETECTED
        self.phase_start_time = 0.0

    def feed_sample(self, timestamp: float, pitch_velocity: float) -> bool:
        """
        Injecte un échantillon de vitesse angulaire de tangage (pitch gyro).
        Retourne True dès qu'un hochement franc est validé.
        """
        self.history.append((timestamp, pitch_velocity))

        now = timestamp

        # Phase 1 : Tête qui bascule vers le bas
        if self.phase == "IDLE":
            if pitch_velocity > self.pitch_threshold:
                self.phase = "PITCH_DOWN"
                self.phase_start_time = now

        # Phase 2 : Tête qui remonte
        elif self.phase == "PITCH_DOWN":
            # Timeout si le mouvement est trop lent
            if now - self.phase_start_time > self.time_window:
                self.phase = "IDLE"
            elif pitch_velocity < -self.pitch_threshold:
                self.phase = "PITCH_UP"

        # Phase 3 : Retour à la position normale -> Validation
        elif self.phase == "PITCH_UP":
            if now - self.phase_start_time > self.time_window:
                self.phase = "IDLE"
            elif abs(pitch_velocity) < (self.pitch_threshold * 0.4):
                self.phase = "IDLE"
                print(f"[IMU] Hochement de tête franc validé ! (Durée: {now - self.phase_start_time:.2f}s)")
                return True

        return False
