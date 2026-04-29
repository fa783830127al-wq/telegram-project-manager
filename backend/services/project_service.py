from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..database.models import Project, User, Task, File, Log, UserRole, ProjectStatus, TaskStatus
from datetime import datetime

class ProjectService:
    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def create_user_if_not_exists(self, telegram_id, username, role=UserRole.EMPLOYEE):
        result = await self.db.execute(select(User).where(User.id == telegram_id))
        user = result.scalars().first()
        if not user:
            user = User(id=telegram_id, username=username, role=role)
            self.db.add(user)
            await self.db.commit()
        return user

    async def create_project(self, name, owner_id, drive_folder_id):
        project = Project(name=name, owner_id=owner_id, drive_folder_id=drive_folder_id)
        self.db.add(project)
        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def get_user_projects(self, user_id):
        result = await self.db.execute(select(Project).where(Project.owner_id == user_id))
        return result.scalars().all()

    async def get_project_by_id(self, project_id):
        result = await self.db.execute(select(Project).where(Project.id == project_id))
        return result.scalars().first()

    async def add_task(self, project_id, title, assigned_to=None):
        task = Task(project_id=project_id, title=title, assigned_to=assigned_to)
        self.db.add(task)
        await self.db.commit()
        return task

    async def add_file(self, project_id, name, drive_link, drive_file_id):
        file_record = File(project_id=project_id, name=name, drive_link=drive_link, drive_file_id=drive_file_id)
        self.db.add(file_record)
        await self.db.commit()
        return file_record

    async def log_action(self, user_id, action):
        log = Log(user_id=user_id, action=action)
        self.db.add(log)
        await self.db.commit()
