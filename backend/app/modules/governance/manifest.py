from ...modules.spec import ModuleSpec
from ...routers import admin, reports

MODULE = ModuleSpec(
    key="governance",
    name="平台治理与数据统计",
    routers=(admin.router, reports.router),
    dependencies=(
        "accounts",
        "content",
        "trade",
        "carpool",
        "activity",
        "match",
        "communication",
    ),
)

