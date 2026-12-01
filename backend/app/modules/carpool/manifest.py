from ...modules.spec import ModuleSpec
from ...routers import carpool

MODULE = ModuleSpec(
    key="carpool",
    name="拼车",
    routers=(carpool.router,),
    dependencies=("accounts", "content"),
)

