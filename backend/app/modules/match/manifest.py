from ...modules.spec import ModuleSpec
from ...routers import match

MODULE = ModuleSpec(
    key="match",
    name="校园恋爱匹配",
    routers=(match.router,),
    dependencies=("accounts",),
)

