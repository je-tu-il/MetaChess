"""
Envoi automatisé de messages WhatsApp à soi-même.
Prend en charge :
1. CallMeBot API (Gratuit, instantané, sans infrastructure)
2. Meta WhatsApp Cloud API (Officiel Meta)
3. Twilio WhatsApp API
"""

import os
import urllib.parse
import requests

class WhatsAppSender:
    def __init__(self, method: str = "callmebot"):
        self.method = method

    def send_to_self(self, message: str) -> bool:
        """Envoie un message WhatsApp directement à son propre numéro."""
        if not message.strip():
            print("[WhatsApp] Message vide, abandon.")
            return False

        if self.method == "callmebot":
            return self._send_callmebot(message)
        elif self.method == "meta_cloud":
            return self._send_meta_cloud(message)
        elif self.method == "twilio":
            return self._send_twilio(message)
        else:
            print(f"[WhatsApp] Méthode inconnue : {self.method}")
            return False

    def _send_callmebot(self, message: str) -> bool:
        """
        Envoi via CallMeBot (idéal pour envoyer à soi-même sans serveur lourd).
        Variables d'environnement :
        - WHATSAPP_PHONE (ex: +33612345678)
        - CALLMEBOT_APIKEY (obtenu gratuitement via bot WhatsApp)
        """
        phone = os.getenv("WHATSAPP_PHONE")
        apikey = os.getenv("CALLMEBOT_APIKEY")

        if not phone or not apikey:
            print("[WhatsApp] WHATSAPP_PHONE ou CALLMEBOT_APIKEY manquant dans l'environnement.")
            print(f"[WhatsApp] [Simulation] Envoi du message : \"{message}\"")
            return False

        encoded_text = urllib.parse.quote(message)
        url = f"https://api.callmebot.com/whatsapp.php?phone={phone}&text={encoded_text}&apikey={apikey}"

        try:
            res = requests.get(url, timeout=10)
            if res.status_code == 200:
                print(f"[WhatsApp] Message envoyé avec succès via CallMeBot !")
                return True
            else:
                print(f"[WhatsApp] Erreur CallMeBot : {res.status_code} - {res.text}")
                return False
        except Exception as e:
            print(f"[WhatsApp] Erreur réseau CallMeBot : {e}")
            return False

    def _send_meta_cloud(self, message: str) -> bool:
        """Envoi via Meta WhatsApp Cloud API."""
        phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
        access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
        recipient = os.getenv("WHATSAPP_PHONE")

        if not phone_number_id or not access_token or not recipient:
            print("[WhatsApp] Identifiants Meta Cloud API manquants.")
            return False

        url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": recipient,
            "type": "text",
            "text": {"body": message}
        }
        try:
            res = requests.post(url, json=payload, headers=headers, timeout=10)
            return res.status_code == 200
        except Exception as e:
            print(f"[WhatsApp] Erreur Meta Cloud API : {e}")
            return False

    def _send_twilio(self, message: str) -> bool:
        """Envoi via Twilio WhatsApp."""
        sid = os.getenv("TWILIO_ACCOUNT_SID")
        token = os.getenv("TWILIO_AUTH_TOKEN")
        from_number = os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
        to_number = f"whatsapp:{os.getenv('WHATSAPP_PHONE')}"

        if not sid or not token:
            print("[WhatsApp] Identifiants Twilio manquants.")
            return False

        try:
            url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
            data = {"From": from_number, "To": to_number, "Body": message}
            res = requests.post(url, data=data, auth=(sid, token), timeout=10)
            return res.status_code in [200, 201]
        except Exception as e:
            print(f"[WhatsApp] Erreur Twilio : {e}")
            return False
