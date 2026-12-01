from ...modules.spec import ModuleSpec
from ...routers import advisors, comments, posts

MODULE = ModuleSpec(
    key="content",
    name="内容与互动",
    routers=(posts.router, comments.router, advisors.router),
    dependencies=("accounts",),
)

