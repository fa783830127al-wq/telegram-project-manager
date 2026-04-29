from ..database.db import execute_query
from .drive_service import drive_service

class ProjectService:
    @staticmethod
    def create_project(name, owner_id, priority='Medium', deadline=None):
        # 1. Create folder in Drive
        # Structure: ROOT/users/user_id/project_name/
        # For simplicity, we'll create a project folder directly or under a main app folder
        folder_id = drive_service.create_folder(name)
        
        # 2. Save to DB
        query = """
        INSERT INTO projects (name, owner_id, priority, deadline, drive_folder_id)
        VALUES (?, ?, ?, ?, ?)
        """
        project_id = execute_query(query, (name, owner_id, priority, deadline, folder_id), commit=True)
        return project_id

    @staticmethod
    def get_user_projects(user_id):
        query = "SELECT * FROM projects WHERE owner_id = ?"
        return execute_query(query, (user_id,))

    @staticmethod
    def get_project(project_id):
        query = "SELECT * FROM projects WHERE id = ?"
        res = execute_query(query, (project_id,))
        return res[0] if res else None

    @staticmethod
    def add_task(project_id, title, assigned_to=None):
        query = "INSERT INTO tasks (project_id, title, assigned_to) VALUES (?, ?, ?)"
        return execute_query(query, (project_id, title, assigned_to), commit=True)

    @staticmethod
    def get_project_tasks(project_id):
        query = "SELECT * FROM tasks WHERE project_id = ?"
        return execute_query(query, (project_id,))

    @staticmethod
    def add_file(project_id, name, drive_link):
        query = "INSERT INTO files (project_id, name, drive_link) VALUES (?, ?, ?)"
        return execute_query(query, (project_id, name, drive_link), commit=True)

    @staticmethod
    def get_project_files(project_id):
        query = "SELECT * FROM files WHERE project_id = ?"
        return execute_query(query, (project_id,))

project_service = ProjectService()
