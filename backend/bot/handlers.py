from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from ..services.project_service import ProjectService
from ..services.drive_service import DriveService
from ..database.db import AsyncSessionLocal
import os

# States for ConversationHandler
CREATE_PROJECT_NAME = 1
UPLOAD_FILE = 2

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    async with AsyncSessionLocal() as session:
        service = ProjectService(session)
        # Check if user is admin based on env
        role = "admin" if str(user.id) == os.getenv("ADMIN_ID") else "employee"
        await service.create_user_if_not_exists(user.id, user.username)
    
    keyboard = [
        [InlineKeyboardButton("📁 مشاريعي", callback_data="my_projects")],
        [InlineKeyboardButton("➕ إنشاء مشروع", callback_data="create_project")],
        [InlineKeyboardButton("📊 استهلاك المساحة", callback_data="storage_usage")],
        [InlineKeyboardButton("⚙️ الإعدادات", callback_data="settings")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("أهلاً بك في نظام إدارة المشاريع! 🚀\nاختر من القائمة أدناه:", reply_markup=reply_markup)

async def my_projects(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    async with AsyncSessionLocal() as session:
        service = ProjectService(session)
        projects = await service.get_user_projects(query.from_user.id)
    
    if not projects:
        await query.edit_message_text("ليس لديك أي مشاريع حالياً. قم بإنشاء واحد جديد!")
        return

    keyboard = []
    for p in projects:
        # Use project ID in callback to keep it short
        keyboard.append([InlineKeyboardButton(f"📁 {p.name}", callback_data=f"p_{p.id}")])
    
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text("قائمة مشاريعك:", reply_markup=reply_markup)

async def project_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    project_id = int(query.data.split('_')[1])
    async with AsyncSessionLocal() as session:
        service = ProjectService(session)
        project = await service.get_project_by_id(project_id)
    
    if not project:
        await query.edit_message_text("المشروع غير موجود.")
        return

    context.user_data['current_project_id'] = project_id
    
    keyboard = [
        [InlineKeyboardButton("📂 رفع ملف", callback_data=f"up_{project_id}")],
        [InlineKeyboardButton("📋 المهام", callback_data=f"tasks_{project_id}")],
        [InlineKeyboardButton("👥 الفريق", callback_data=f"team_{project_id}")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="my_projects")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(f"مشروع: {project.name}\nالحالة: {project.status.value}", reply_markup=reply_markup)

async def storage_usage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    drive = DriveService()
    usage = await drive.get_storage_usage()
    
    limit = int(usage.get('limit', 0)) / (1024**3)
    used = int(usage.get('usage', 0)) / (1024**3)
    
    text = f"📊 استهلاك المساحة في Google Drive:\n"
    text += f"المستخدم: {used:.2f} GB\n"
    text += f"الإجمالي: {limit:.2f} GB\n"
    text += f"المتبقي: {(limit-used):.2f} GB"
    
    keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="main_menu")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def main_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("📁 مشاريعي", callback_data="my_projects")],
        [InlineKeyboardButton("➕ إنشاء مشروع", callback_data="create_project")],
        [InlineKeyboardButton("📊 استهلاك المساحة", callback_data="storage_usage")],
        [InlineKeyboardButton("⚙️ الإعدادات", callback_data="settings")]
    ]
    await query.edit_message_text("القائمة الرئيسية:", reply_markup=InlineKeyboardMarkup(keyboard))
