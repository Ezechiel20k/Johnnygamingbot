import requests
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

SITE_URL = "https://johnnygaming.org"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 11; Mobile) AppleWebKit/537.36 Chrome/91.0 Mobile Safari/537.36"
}

def search_game(game_name: str) -> dict | None:
    """
    Recherche un jeu sur johnnygaming.org via la barre de recherche Blogger.
    Retourne un dict avec title, url, images ou None si pas trouvé.
    """
    try:
        # Recherche via le moteur de recherche Blogger
        search_url = f"{SITE_URL}/search?q={requests.utils.quote(game_name)}"
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Trouver les articles dans les résultats
        articles = soup.find_all("article") or soup.find_all(class_="post-outer") or soup.find_all(class_="item-post")

        if not articles:
            # Essai avec sélecteurs alternatifs Blogger
            articles = soup.find_all("div", class_=lambda c: c and ("post" in c.lower() or "item" in c.lower()))

        if not articles:
            logger.warning(f"Aucun article trouvé pour: {game_name}")
            return None

        # Prendre le premier résultat
        first_article = articles[0]

        # Extraire le lien de l'article
        link_tag = first_article.find("a", href=True)
        article_url = None
        if link_tag:
            href = link_tag["href"]
            if href.startswith("http"):
                article_url = href
            else:
                article_url = SITE_URL + href

        if not article_url:
            return None

        # Scraper l'article complet pour les images
        return scrape_article(article_url)

    except Exception as e:
        logger.error(f"Erreur search_game: {e}")
        return None


def scrape_article(article_url: str) -> dict | None:
    """
    Scrape un article pour extraire titre, images et infos.
    """
    try:
        response = requests.get(article_url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # ─── TITRE ───────────────────────────────────────
        title = None
        title_tag = soup.find("h1", class_=lambda c: c and "post" in c.lower()) \
                    or soup.find("h1") \
                    or soup.find("h2", class_=lambda c: c and "post" in c.lower())
        if title_tag:
            title = title_tag.get_text(strip=True)

        if not title:
            title_meta = soup.find("meta", property="og:title")
            if title_meta:
                title = title_meta.get("content", "Jeu inconnu")

        # ─── IMAGES ──────────────────────────────────────
        images = []

        # D'abord les images og: (miniatures)
        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            images.append(og_image["content"])

        # Ensuite toutes les images dans le corps de l'article
        post_body = soup.find(class_=lambda c: c and ("post-body" in c or "entry-content" in c or "post-content" in c))
        if post_body:
            for img in post_body.find_all("img", src=True):
                src = img["src"]
                # Filtrer les petites icônes/décorations
                if src.startswith("http") and src not in images:
                    # Upscaler les images Blogger si besoin
                    src = upgrade_blogger_image(src)
                    images.append(src)

        # Dédupliquer et limiter à 5
        images = list(dict.fromkeys(images))[:5]

        return {
            "title": title or "Jeu sans titre",
            "url": article_url,
            "images": images,
        }

    except Exception as e:
        logger.error(f"Erreur scrape_article ({article_url}): {e}")
        return None


def get_password_from_url(url: str) -> str | None:
    """
    Scrape un article et extrait le mot de passe depuis la section 'MOT DE PASSE'.
    Retourne le mot de passe ou None si aucun requis.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Chercher tous les textes dans la page
        full_text = soup.get_text(separator="\n")
        lines = [line.strip() for line in full_text.split("\n") if line.strip()]

        # Trouver la ligne "MOT DE PASSE" et récupérer la valeur suivante
        for i, line in enumerate(lines):
            if "MOT DE PASSE" in line.upper() or "MOT_DE_PASSE" in line.upper() or "PASSWORD" in line.upper():
                # La valeur est sur la ligne suivante
                if i + 1 < len(lines):
                    value = lines[i + 1].strip()
                    # Si "aucun" → pas de mot de passe
                    if "aucun" in value.lower() or "no password" in value.lower() or "none" in value.lower():
                        return None
                    return value

        # Essai via balises HTML spécifiques (cartes info techniques du site)
        # Chercher dans les div/span qui contiennent le mot de passe
        all_elements = soup.find_all(string=lambda text: text and "MOT DE PASSE" in text.upper())
        for el in all_elements:
            parent = el.parent
            # Chercher le texte enfant suivant (la valeur)
            siblings = list(parent.parent.children)
            for i, sib in enumerate(siblings):
                if hasattr(sib, 'get_text') and "MOT DE PASSE" in sib.get_text().upper():
                    # Chercher dans les éléments suivants du même conteneur
                    next_sib = siblings[i + 1] if i + 1 < len(siblings) else None
                    if next_sib and hasattr(next_sib, 'get_text'):
                        value = next_sib.get_text(strip=True)
                        if value:
                            if "aucun" in value.lower():
                                return None
                            return value

        return None

    except Exception as e:
        logger.error(f"Erreur get_password_from_url: {e}")
        return None


def upgrade_blogger_image(url: str) -> str:
    """
    Convertit les URLs d'images Blogger basse résolution en haute résolution.
    Ex: /s72-c/ → /s1200/
    """
    import re
    # Remplacer les tailles Blogger dans l'URL
    url = re.sub(r"/s\d+-c/", "/s1200/", url)
    url = re.sub(r"/s\d+/", "/s1200/", url)
    return url
