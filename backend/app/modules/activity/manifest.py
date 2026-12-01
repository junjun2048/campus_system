from ...modules.spec import ModuleSpec
from ...routers import activity

MODULE = ModuleSpec(
    key="activity",
    name="校园活动",
    routers=(activity.router,),
    dependencies=("accounts", "content"),
)

