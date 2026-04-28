import asyncio
import logging
import feedparser
import json
import os
from scraper import scrape_article

logger = logging.getLogger(__name__)

RSS_URL = "https://johnnygaming.org/feeds/posts/default?alt=rss"
SEEN_FILE = "seen_posts.json"
CHECK_INTERVAL = 300  # Vérifie toutes les 5 minutes

def load_seen_posts() -> set:
    """Charge les IDs des posts déjà envoyés"""
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_seen_posts(seen: set):
    """Sauvegarde les IDs des posts déjà envoyés"""
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

async def start_rss_checker(app):
    """
    Boucle infinie qui vérifie le RSS de johnnygaming.org
    et broadcast les nouveaux posts.
    """
    from bot import broadcast_new_game

    logger.info("📡 RSS Checker démarré — vérifie toutes les 5 minutes")
    seen_posts = load_seen_posts()

    # Premier lancement : marquer tous les posts existants comme déjà vus
    # pour ne pas spammer au démarrage
    if not seen_posts:
        feed = feedparser.parse(RSS_URL)
        for entry in feed.entries:
            seen_posts.add(entry.link)
        save_seen_posts(seen_posts)
        logger.info(f"✅ {len(seen_posts)} posts existants marqués comme vus au démarrage")

    while True:
        try:
            await asyncio.sleep(CHECK_INTERVAL)
            logger.info("🔍 Vérification RSS...")

            feed = feedparser.parse(RSS_URL)

            new_posts = []
            for entry in feed.entries:
                if entry.link not in seen_posts:
                    new_posts.append(entry)

            if new_posts:
                logger.info(f"🆕 {len(new_posts)} nouveau(x) post(s) détecté(s) !")
                for entry in new_posts:
                    try:
                        # Scraper l'article complet pour avoir les images
                        result = scrape_article(entry.link)
                        if result:
                            await broadcast_new_game(app, result)
                            logger.info(f"📢 Broadcasted: {result['title']}")
                        seen_posts.add(entry.link)
                        save_seen_posts(seen_posts)
                        # Attendre 2s entre chaque post pour éviter le spam
                        await asyncio.sleep(2)
                    except Exception as e:
                        logger.error(f"Erreur broadcast post {entry.link}: {e}")
            else:
                logger.info("✅ Aucun nouveau post")

        except Exception as e:
            logger.error(f"Erreur RSS checker: {e}")
            await asyncio.sleep(60)  # Attendre 1 min en cas d'erreur
