from ...modules.spec import ModuleSpec
from ...routers import auth, users

MODULE = ModuleSpec(
    key="accounts",
    name="账号与权限",
    routers=(auth.router, users.router),
)

