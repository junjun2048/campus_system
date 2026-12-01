from ...modules.spec import ModuleSpec
from ...routers import trade

MODULE = ModuleSpec(
    key="trade",
    name="闲置物品交易",
    routers=(trade.router,),
    dependencies=("accounts", "content"),
)

