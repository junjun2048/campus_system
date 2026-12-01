from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.deps import get_current_user
from ..infra.response import ok
from ..schemas.interaction import ReportIn
from ..services import report_service

router = APIRouter(prefix="/reports", tags=["举报"])


@router.post("")
def create(data: ReportIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    report = report_service.create_report(db, user, data.target_type, data.target_id, data.reason)
    return ok({"id": report.id, "status": report.status}, msg="举报已提交，等待管理员核验")
