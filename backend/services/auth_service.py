from ..database.db import get_user, create_user

class AuthService:
    @staticmethod
    def is_admin(user_id):
        user = get_user(user_id)
        return user and user['role'] == 'Admin'

    @staticmethod
    def is_manager(user_id):
        user = get_user(user_id)
        return user and user['role'] in ['Admin', 'Manager']

    @staticmethod
    def register_user(user_id, role='Employee'):
        create_user(user_id, role)

auth_service = AuthService()
