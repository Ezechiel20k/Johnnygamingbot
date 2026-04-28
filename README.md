# 🎮 JOHNNY GAMING BOT — Guide de déploiement complet

## 📁 Fichiers du bot
- `bot.py` — Cerveau principal du bot
- `scraper.py` — Scraping de johnnygaming.org
- `rss_checker.py` — Détection automatique des nouveaux posts
- `database.py` — Stockage des utilisateurs
- `requirements.txt` — Dépendances Python
- `render.yaml` — Config hébergement Render.com

---

## 🔧 ÉTAPE 1 — Préparer les fichiers

1. Sur ton téléphone Android, installe l'app **GitHub** (Play Store)
2. Crée un compte sur **github.com**
3. Crée un nouveau repository (dépôt) : `johnnygamingbot`
4. Upload tous les fichiers du bot dedans

---

## 🤖 ÉTAPE 2 — Ton token BotFather

Dans le fichier `bot.py`, à la ligne :
```
BOT_TOKEN = os.environ.get("BOT_TOKEN", "ENTRE_TON_TOKEN_ICI")
```
Ne touche PAS ce fichier, tu vas entrer le token dans Render (étape 4).

---

## 📢 ÉTAPE 3 — Ajouter le bot à tes canaux

1. Ouvre **@johnnyezgaming** sur Telegram
2. Paramètres du canal → Administrateurs → Ajouter un admin
3. Cherche **@johnnygamingbot** → Ajoute-le avec droit de "Publier des messages"
4. Répète pour **@johnnygamingstorage**

---

## 🚀 ÉTAPE 4 — Déployer sur Render.com (GRATUIT)

1. Va sur **render.com** → Crée un compte (avec ton GitHub)
2. Clique **"New +"** → **"Web Service"** → **Non, choisis "Background Worker"**
3. Connecte ton repo GitHub `johnnygamingbot`
4. Paramètres :
   - **Name** : johnnygamingbot
   - **Runtime** : Python 3
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `python bot.py`
5. Dans **"Environment Variables"** :
   - Key : `BOT_TOKEN`
   - Value : colle ton token BotFather ici
6. Clique **"Create Background Worker"**

✅ Le bot démarre automatiquement et tourne 24h/24 !

---

## ✅ ÉTAPE 5 — Tester le bot

1. Ouvre Telegram → cherche **@johnnygamingbot**
2. Tape `/start`
3. Le menu doit apparaître avec les 3 boutons

---

## 📋 Fonctionnalités du bot

| Fonctionnalité | Statut |
|---|---|
| Menu principal avec boutons | ✅ |
| Recherche jeu sur johnnygaming.org | ✅ |
| 5 images + bouton télécharger | ✅ |
| Mot de passe depuis article | ✅ |
| Notification nouveaux posts (canaux) | ✅ |
| Notification tous les users du bot | ✅ |
| Discussion IA | 🔜 Bientôt disponible |

---

## ❓ Problèmes courants

**Le bot ne répond pas** → Vérifie que le token est bien entré dans Render

**Les images ne s'envoient pas** → Normal si l'article n'a pas d'images publiques (CORS Blogger)

**Erreur canal** → Vérifie que le bot est bien admin de tes canaux

---

## 📞 Format de recherche jeu
Les utilisateurs doivent entrer le nom dans ce format :
`FC 26 ANDROID` (tout en majuscules, version à la fin)
