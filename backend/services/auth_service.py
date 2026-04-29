from ..database.models import UserRole, User
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession

class AuthService:
    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def is_admin(self, user_id):
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        return user and user.role == UserRole.ADMIN

    async def has_permission(self, user_id, required_role):
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        if not user:
            return False
        
        roles_hierarchy = {
            UserRole.ADMIN: 3,
            UserRole.MANAGER: 2,
            UserRole.EMPLOYEE: 1
        }
        
        return roles_hierarchy.get(user.role, 0) >= roles_hierarchy.get(required_role, 0)
