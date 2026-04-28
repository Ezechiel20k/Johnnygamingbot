import sqlite3
import logging

logger = logging.getLogger(__name__)
DB_FILE = "users.db"

def init_db():
    """Initialise la base de données SQLite"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    logger.info("✅ Base de données initialisée")

def add_user(user_id: int, first_name: str):
    """Ajoute un utilisateur s'il n'existe pas déjà"""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "INSERT OR IGNORE INTO users (user_id, first_name) VALUES (?, ?)",
            (user_id, first_name)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Erreur add_user: {e}")

def get_all_users() -> list:
    """Retourne la liste de tous les user_id enregistrés"""
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT user_id FROM users")
        rows = c.fetchall()
        conn.close()
        return [row[0] for row in rows]
    except Exception as e:
        logger.error(f"Erreur get_all_users: {e}")
        return []

# Initialiser la DB au démarrage
init_db()
