from typing import Any

import bcrypt
from starlette.requests import Request
from starlette_admin.contrib.sqla import Admin, ModelView

from admin.provider import UsernameAndPasswordProvider
from core.settings import Settings
from db.sessions import engine
from db.models import User, Admin as AdminModel

admin = Admin(
    engine,
    title="Fast API Admin",
    base_url="/admin",
    secret_key=Settings.ADMIN_SECRET_KEY,
    auth_provider=UsernameAndPasswordProvider(),
)


class AdminModelView(ModelView):
    fields = [AdminModel.id, AdminModel.username]

    async def before_create(self, request: Request, data: dict[str, Any], obj: Any) -> None:
        if data.get("password"):
            password = str(data.get("password")).encode('utf-8')
            obj.password = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')


class UserModelView(ModelView):
    fields = [User.id, User.username]


user_model = UserModelView(User)
admin_model = AdminModelView(AdminModel)

admin.add_view(admin_model)
admin.add_view(user_model)
