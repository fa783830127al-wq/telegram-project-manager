import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from .bot.handlers import start, my_projects, project_detail, storage_usage, main_menu_callback
from .database.db import init_db

# Logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_URL = os.getenv("RENDER_EXTERNAL_URL")

# Initialize Telegram Application
ptb_app = Application.builder().token(TOKEN).build()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Init Database
    await init_db()
    
    # Set Webhook
    if WEBHOOK_URL:
        # Render provides URL without trailing slash usually, but let's be safe
        webhook_path = f"{WEBHOOK_URL.rstrip('/')}/webhook"
        await ptb_app.bot.set_webhook(url=webhook_path)
        logger.info(f"Webhook set to {webhook_path}")
    
    # Register Handlers
    ptb_app.add_handler(CommandHandler("start", start))
    ptb_app.add_handler(CallbackQueryHandler(my_projects, pattern="^my_projects$"))
    ptb_app.add_handler(CallbackQueryHandler(storage_usage, pattern="^storage_usage$"))
    ptb_app.add_handler(CallbackQueryHandler(main_menu_callback, pattern="^main_menu$"))
    ptb_app.add_handler(CallbackQueryHandler(project_detail, pattern="^p_"))
    
    async with ptb_app:
        await ptb_app.start()
        yield
        await ptb_app.stop()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def health_check():
    return {"status": "ok", "message": "Project Manager Bot is running"}

@app.post("/webhook")
async def webhook_handler(request: Request):
    data = await request.json()
    update = Update.de_json(data, ptb_app.bot)
    await ptb_app.process_update(update)
    return Response(status_code=200)

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 10000))
    uvicorn.run(app, host="0.0.0.0", port=port)
