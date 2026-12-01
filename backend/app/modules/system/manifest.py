from ...modules.spec import ModuleSpec
from ...routers import uploads

MODULE = ModuleSpec(
    key="system",
    name="文件与系统",
    routers=(uploads.router,),
    dependencies=("accounts",),
)

