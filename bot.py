import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)
from scraper import search_game, get_password_from_url
from database import add_user, get_all_users

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── CONFIG ───────────────────────────────────────────────
BOT_TOKEN = os.environ.get("BOT_TOKEN", "ENTRE_TON_TOKEN_ICI")
CHANNELS = ["@johnnyezgaming", "@johnnygamingstorage"]

# ─── ÉTATS CONVERSATION ───────────────────────────────────
WAITING_GAME_NAME = 1
WAITING_PASSWORD_LINK = 2

# ─── MENU PRINCIPAL ───────────────────────────────────────
def main_menu_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎮 Télécharger un jeu", callback_data="download")],
        [InlineKeyboardButton("🔑 Mot de passe", callback_data="password")],
        [InlineKeyboardButton("💬 Discuter", callback_data="chat")],
    ])

# ─── /start ───────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.first_name)

    await update.message.reply_text(
        f"👋 Salut *{user.first_name}* !\n\n"
        "Je suis *JOHNNY GAMING BOT* 🎮\n"
        "Que puis-je faire pour vous ?",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard()
    )
    return ConversationHandler.END

# ─── CALLBACK BOUTONS ─────────────────────────────────────
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "download":
        await query.message.reply_text(
            "🎮 *Télécharger un jeu*\n\n"
            "Entrez le nom du jeu dans ce format :\n"
            "`FC 26 ANDROID`",
            parse_mode="Markdown"
        )
        return WAITING_GAME_NAME

    elif data == "password":
        await query.message.reply_text(
            "🔑 *Mot de passe*\n\n"
            "Envoyez-moi le *lien de l'article* du jeu :\n"
            "_(ex: https://johnnygaming.org/...)_",
            parse_mode="Markdown"
        )
        return WAITING_PASSWORD_LINK

    elif data == "chat":
        await query.message.reply_text(
            "💬 Cette fonctionnalité n'est pas encore disponible.\n"
            "Elle sera disponible très bientôt ! 🚀",
            reply_markup=main_menu_keyboard()
        )
        return ConversationHandler.END

    elif data == "menu":
        await query.message.reply_text(
            "🎮 *JOHNNY GAMING BOT*\nQue puis-je faire pour vous ?",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard()
        )
        return ConversationHandler.END

# ─── RECHERCHE JEU ────────────────────────────────────────
async def handle_game_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    game_name = update.message.text.strip()

    msg = await update.message.reply_text(f"🔍 Recherche de *{game_name}*...", parse_mode="Markdown")

    result = search_game(game_name)

    if not result:
        await msg.edit_text(
            f"❌ Aucun résultat pour *{game_name}*.\n\n"
            "Vérifiez le nom et réessayez.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 Réessayer", callback_data="download")],
                [InlineKeyboardButton("🏠 Menu principal", callback_data="menu")],
            ])
        )
        return ConversationHandler.END

    await msg.delete()
    await send_game_result(update.message, result)
    return ConversationHandler.END

async def send_game_result(message, result):
    """Envoie titre + images + bouton télécharger"""
    title = result.get("title", "Jeu")
    images = result.get("images", [])[:5]
    download_url = result.get("url", "#")

    caption = f"🎮 *{title}*\n\n📥 Appuyez sur le bouton pour télécharger !"

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📥 TÉLÉCHARGER", url=download_url)],
        [InlineKeyboardButton("🏠 Menu principal", callback_data="menu")],
    ])

    if images:
        media_group = []
        for i, img_url in enumerate(images):
            if i == 0:
                media_group.append(InputMediaPhoto(media=img_url, caption=caption, parse_mode="Markdown"))
            else:
                media_group.append(InputMediaPhoto(media=img_url))

        try:
            await message.reply_media_group(media=media_group)
            await message.reply_text("👆 Appuyez pour télécharger :", reply_markup=keyboard)
        except Exception as e:
            logger.error(f"Erreur envoi images: {e}")
            await message.reply_text(caption, parse_mode="Markdown", reply_markup=keyboard)
    else:
        await message.reply_text(caption, parse_mode="Markdown", reply_markup=keyboard)

# ─── MOT DE PASSE ─────────────────────────────────────────
async def handle_password_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if "johnnygaming.org" not in url:
        await update.message.reply_text(
            "⚠️ Le lien doit être un article de *johnnygaming.org*",
            parse_mode="Markdown"
        )
        return WAITING_PASSWORD_LINK

    msg = await update.message.reply_text("🔍 Recherche du mot de passe...")
    password = get_password_from_url(url)

    if password:
        await msg.edit_text(
            f"🔑 *Mot de passe trouvé :*\n\n`{password}`",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 Menu principal", callback_data="menu")]
            ])
        )
    else:
        await msg.edit_text(
            "✅ *Aucun mot de passe requis* pour ce jeu !",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 Menu principal", callback_data="menu")]
            ])
        )
    return ConversationHandler.END

# ─── ANNULER ──────────────────────────────────────────────
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ Action annulée.",
        reply_markup=main_menu_keyboard()
    )
    return ConversationHandler.END

# ─── MESSAGE INCONNU ──────────────────────────────────────
async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Bonjour ! Je suis *JOHNNY GAMING BOT* 🎮\nQue puis-je faire pour vous ?",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard()
    )

# ─── BROADCAST (appelé par rss_checker) ───────────────────
async def broadcast_new_game(app, result):
    """Envoie un nouveau jeu à tous les canaux + tous les users du bot"""
    title = result.get("title", "Nouveau jeu")
    images = result.get("images", [])[:5]
    download_url = result.get("url", "#")

    caption = f"🎮 *{title}*\n\n🆕 Nouveau jeu disponible sur Johnny Gaming !\n📥 Téléchargez maintenant !"
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📥 TÉLÉCHARGER", url=download_url)],
    ])

    targets = CHANNELS + get_all_users()

    for target in targets:
        try:
            if images:
                media_group = []
                for i, img_url in enumerate(images):
                    if i == 0:
                        media_group.append(InputMediaPhoto(media=img_url, caption=caption, parse_mode="Markdown"))
                    else:
                        media_group.append(InputMediaPhoto(media=img_url))
                await app.bot.send_media_group(chat_id=target, media=media_group)
                await app.bot.send_message(chat_id=target, text="👆 Cliquez pour télécharger :", reply_markup=keyboard)
            else:
                await app.bot.send_message(chat_id=target, text=caption, parse_mode="Markdown", reply_markup=keyboard)
        except Exception as e:
            logger.error(f"Erreur broadcast vers {target}: {e}")

# ─── MAIN ─────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CallbackQueryHandler(button_handler),
        ],
        states={
            WAITING_GAME_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_game_search)
            ],
            WAITING_PASSWORD_LINK: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_password_request)
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            CommandHandler("start", start),
        ],
        per_message=False,
    )

    app.add_handler(conv_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_message))

    # Lance le checker RSS en parallèle
    from rss_checker import start_rss_checker
    import asyncio

    async def post_init(application):
        asyncio.create_task(start_rss_checker(application))

    app.post_init = post_init

    logger.info("🚀 JOHNNY GAMING BOT démarré !")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
