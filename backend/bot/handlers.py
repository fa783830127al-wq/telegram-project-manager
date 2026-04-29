import os
from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from .keyboards import main_menu_kb, project_view_kb, projects_list_kb
from ..services.auth_service import auth_service
from ..services.project_service import project_service
from ..services.drive_service import drive_service
from ..database.db import log_action

router = Router()

class ProjectStates(StatesGroup):
    waiting_for_project_name = State()
    waiting_for_file = State()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    auth_service.register_user(user_id)
    log_action(user_id, "Started bot")
    await message.answer("مرحباً بك في نظام إدارة المشاريع 🚀\nاختر من القائمة أدناه:", reply_markup=main_menu_kb())

@router.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.edit_text("القائمة الرئيسية:", reply_markup=main_menu_kb())

@router.callback_query(F.data == "my_projects")
async def show_projects(callback: types.CallbackQuery):
    projects = project_service.get_user_projects(callback.from_user.id)
    if not projects:
        await callback.message.edit_text("ليس لديك مشاريع حالياً.", reply_markup=main_menu_kb())
        return
    await callback.message.edit_text("مشاريعك الحالية:", reply_markup=projects_list_kb(projects))

@router.callback_query(F.data == "create_project")
async def start_create_project(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(ProjectStates.waiting_for_project_name)
    await callback.message.edit_text("أرسل اسم المشروع الجديد:")

@router.message(ProjectStates.waiting_for_project_name)
async def process_project_name(message: types.Message, state: FSMContext):
    project_name = message.text
    user_id = message.from_user.id
    
    # Create project
    project_id = project_service.create_project(project_name, user_id)
    log_action(user_id, f"Created project: {project_name}")
    
    await state.clear()
    await message.answer(f"✅ تم إنشاء المشروع: {project_name}", reply_markup=project_view_kb(project_id))

@router.callback_query(F.data.startswith("pv_"))
async def view_project(callback: types.CallbackQuery):
    project_id = int(callback.data.split("_")[1])
    project = project_service.get_project(project_id)
    if not project:
        await callback.answer("المشروع غير موجود!")
        return
    
    text = f"📁 مشروع: {project['name']}\n"
    text += f"📊 الحالة: {project['status']}\n"
    text += f"🚩 الأولوية: {project['priority']}\n"
    
    await callback.message.edit_text(text, reply_markup=project_view_kb(project_id))

@router.callback_query(F.data.startswith("up_"))
async def start_upload_file(callback: types.CallbackQuery, state: FSMContext):
    project_id = int(callback.data.split("_")[1])
    await state.update_data(current_project_id=project_id)
    await state.set_state(ProjectStates.waiting_for_file)
    await callback.message.answer("يرجى إرسال الملف (مستند، صورة، أو فيديو):")

@router.message(ProjectStates.waiting_for_file, F.document | F.photo | F.video)
async def handle_file_upload(message: types.Message, state: FSMContext, bot):
    data = await state.get_data()
    project_id = data.get("current_project_id")
    project = project_service.get_project(project_id)
    
    if not project:
        await message.answer("خطأ: لم يتم العثور على المشروع.")
        return

    # Get file info
    if message.document:
        file_id = message.document.file_id
        file_name = message.document.file_name
    elif message.photo:
        file_id = message.photo[-1].file_id
        file_name = f"photo_{message.date.timestamp()}.jpg"
    elif message.video:
        file_id = message.video.file_id
        file_name = message.video.file_name or f"video_{message.date.timestamp()}.mp4"

    status_msg = await message.answer("⏳ جاري التحميل إلى Google Drive...")
    
    # Download from Telegram
    file = await bot.get_file(file_id)
    file_path = f"temp_{file_id}"
    await bot.download_file(file.file_path, file_path)
    
    try:
        # Upload to Drive
        drive_link = drive_service.upload_file(file_path, project['drive_folder_id'], file_name)
        
        # Save to DB
        project_service.add_file(project_id, file_name, drive_link)
        log_action(message.from_user.id, f"Uploaded file: {file_name} to project {project_id}")
        
        await status_msg.edit_text(f"✅ تم الرفع بنجاح!\n🔗 الرابط: {drive_link}")
    except Exception as e:
        await status_msg.edit_text(f"❌ حدث خطأ أثناء الرفع: {str(e)}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
        await state.clear()

@router.callback_query(F.data == "storage_usage")
async def show_storage(callback: types.CallbackQuery):
    info = drive_service.get_storage_info()
    usage_gb = info['usage'] / (1024**3)
    limit_gb = info['limit'] / (1024**3)
    
    text = "📊 استهلاك مساحة التخزين (Google Drive):\n"
    text += f"استخدام: {usage_gb:.2f} GB\n"
    text += f"الإجمالي: {limit_gb:.2f} GB"
    
    await callback.message.edit_text(text, reply_markup=main_menu_kb())
