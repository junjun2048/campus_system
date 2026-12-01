from fastapi import APIRouter, Depends, File, UploadFile

from ..core.deps import get_current_user
from ..infra.response import ok
from ..infra.uploads import save_image

router = APIRouter(prefix="/upload", tags=["上传"])


@router.post("/image")
def upload_image(file: UploadFile = File(...), user=Depends(get_current_user)):
    url = save_image(file)
    return ok({"url": url}, msg="上传成功")
