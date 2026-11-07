# 🕶️ Ray-Ban Meta : Projets Développeur & MetaChess

Ce dépôt contient la documentation complète pour passer vos lunettes **Ray-Ban Meta** en mode développeur, ainsi que le code source complet de deux projets innovants :

1. **Projet 1 (Nod-to-WhatsApp)** : Déclenchement automatique par un hochement de tête franc, enregistrement de la voix, transcription par IA (Whisper) et envoi du message texte sur votre WhatsApp.
2. **Projet 2 (MetaChess)** : Détection automatique d'un échiquier via la caméra POV des lunettes, identification de votre camp (Blancs ou Noirs), calcul du meilleur coup par **Stockfish**, et annonce vocale discrète dans les haut-parleurs des lunettes.

---

## 🛠️ Partie 1 : Passer les Ray-Ban Meta en Mode Développeur

### 1. Comprendre l'architecture matérielle
Les Ray-Ban Meta fonctionnent sur un processeur basse consommation **Qualcomm Snapdragon AR1 Gen 1** avec un RTOS fermé.
- **Les applications ne tournent pas directement "dans" la puce des lunettes** comme une application Android autonome.
- **Les lunettes sont un concentrateur de capteurs et de périphériques** (Caméra 12 MP, 5 micros, IMU accéléromètre/gyroscope, haut-parleurs audio spatiaux, pavé tactile).
- Le calcul s'exécute sur votre **smartphone compagnon** (ou un serveur distant lié) qui communique avec les lunettes via Bluetooth Low Energy et Wi-Fi Direct au travers du **Meta Wearables Device Access Toolkit (DAT)**.

### 2. Débloquer le Mode Développeur dans l'application Meta
1. Ouvrez l'application **Meta AI** (ou **Meta View**) sur votre smartphone (iOS ou Android).
2. Assurez-vous que l'application et les lunettes sont à jour (firmware v125 ou supérieur).
3. Rendez-vous dans **Paramètres** (icône d'engrenage ou de profil en bas à droite).
4. Descendez tout en bas et appuyez sur **Informations sur l'application** (*App Info*) ou **À propos** (*About*).
5. Repérez la ligne indiquant le numéro de version (ex: `Version 272.0.x`).
6. **Tapotez rapidement 5 fois d'affilée sur le numéro de version**.
7. Une notification (toast) apparaît : **"Developer mode unlocked"** (Mode développeur débloqué).
8. Revenez au menu principal des Paramètres : un nouveau menu **Developer Mode** est apparu.
9. Basculez l'interrupteur sur **ON**. Cela active les outils de test, le streaming de débogage et l'accès au toolkit.

### 3. Portail Développeur & SDK Officiels
Pour compiler des applications natives exploitant les capteurs :
- Enregistrez-vous sur le [Portail Développeur Meta Wearables](https://wearables.developer.meta.com/).
- Vous aurez accès aux SDKs :
  - **Android SDK** : `com.meta.wearable:mwdat-core` (disponible via Maven/GitHub `meta/meta-wearables-dat-android`).
  - **iOS SDK** : Swift Package `meta/meta-wearables-dat-ios`.
  - **Web App Toolkit** : pour émuler et tester le flux des lunettes.

---

## 🗣️ Projet 1 : Hochement de tête -> Transcription -> WhatsApp

### Principe de fonctionnement
```
[ Hochement de tête ] -> Détection IMU (Pitch descente puis montée)
       ↓
[ Bip sonore dans les lunettes ] -> Début d'enregistrement micro
       ↓
[ VAD (Voice Activity Detection) ] -> Arrêt automatique après 1.5s de silence
       ↓
[ Transcription Whisper ] -> Conversion audio en texte en < 500 ms
       ↓
[ API WhatsApp (CallMeBot ou Meta) ] -> Message reçu sur votre propre compte WhatsApp
```

### Installation & Lancement
```bash
cd project1_nod_whatsapp
pip install -r ../requirements.txt

# Configurer .env avec votre numéro WhatsApp et la clé CallMeBot :
# 1. Ajoutez +34 911 06 91 80 à vos contacts WhatsApp
# 2. Envoyez-lui : "I allow callmebot to send me messages"
# 3. Copiez la clé reçue dans .env

python main.py
```

---

## ♟️ Projet 2 : MetaChess (Vision POV + Stockfish + Audio)

### Principe de fonctionnement
```
[ Caméra Ray-Ban Meta ] -> Capture de l'image de l'échiquier
       ↓
[ Vision IA ] -> Détection des 64 cases, pièces et perspective
       ↓
[ Détermination du camp ] -> Pièces au bas de l'image (au premier plan) = Votre camp (Blancs/Noirs)
       ↓
[ Conversion FEN ] -> Génération de la chaîne de position FEN standard
       ↓
[ Moteur Stockfish ] -> Calcul du meilleur coup en < 1 seconde
       ↓
[ Traduction vocale ] -> "Cavalier prend en d5, échec"
       ↓
[ Haut-parleurs lunettes ] -> Diffusion discrète du coup dans vos oreilles
```

### Lancement du pipeline MetaChess
```bash
pip install -r requirements.txt
python metachess_pipeline.py
```

### Personnalisation de Stockfish
- Placez le binaire officiel `stockfish.exe` dans la racine du projet ou définissez la variable `STOCKFISH_PATH` dans `.env`.
- Si aucun binaire n'est configuré, MetaChess bascule automatiquement sur l'API d'évaluation Cloud de Lichess / Stockfish sans nécessiter d'installation locale.
