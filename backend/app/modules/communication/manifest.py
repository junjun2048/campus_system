from ...modules.spec import ModuleSpec
from ...routers import messages, notifications

MODULE = ModuleSpec(
    key="communication",
    name="站内消息与通知",
    routers=(messages.router, notifications.router),
    dependencies=("accounts",),
)

