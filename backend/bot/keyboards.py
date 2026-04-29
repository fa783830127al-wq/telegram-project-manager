from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_kb():
    keyboard = [
        [InlineKeyboardButton(text="📁 مشاريعي", callback_data="my_projects")],
        [InlineKeyboardButton(text="➕ إنشاء مشروع", callback_data="create_project")],
        [InlineKeyboardButton(text="📊 مساحة التخزين", callback_data="storage_usage")],
        [InlineKeyboardButton(text="⚙️ الإعدادات", callback_data="settings")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def project_view_kb(project_id):
    keyboard = [
        [InlineKeyboardButton(text="📂 رفع ملف", callback_data=f"up_{project_id}")],
        [InlineKeyboardButton(text="📋 المهام", callback_data=f"ts_{project_id}")],
        [InlineKeyboardButton(text="👥 الفريق", callback_data=f"tm_{project_id}")],
        [InlineKeyboardButton(text="🔙 عودة", callback_data="my_projects")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def projects_list_kb(projects):
    keyboard = []
    for p in projects:
        keyboard.append([InlineKeyboardButton(text=f"📁 {p['name']}", callback_data=f"pv_{p['id']}")])
    keyboard.append([InlineKeyboardButton(text="🔙 القائمة الرئيسية", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
