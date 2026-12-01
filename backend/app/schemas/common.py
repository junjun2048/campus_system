from typing import Any

from pydantic import BaseModel


class Envelope(BaseModel):
    code: int = 0
    msg: str = "ok"
    data: Any = None


class PageQuery(BaseModel):
    page: int = 1
    page_size: int = 10

    def offset(self) -> int:
        return max(0, (self.page - 1) * self.page_size)
