from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..models.database import get_db
from ..models.user import User
from ..models.auth import PasswordResetRequest
from ..schemas.user import (
    AdminAccountRoleUpdate,
    AdminAccountStatusUpdate,
    AdminPasswordReset,
    AdminPasswordResetRequestResponse,
    AdminUserListResponse,
    UserResponse,
)
from ..services.user_service import UserService
from .auth import get_current_user_dependency

router = APIRouter(prefix="/admin", tags=["管理员功能"])


def get_admin_user(
    current_user: UserResponse = Depends(get_current_user_dependency),
) -> UserResponse:
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限",
        )
    return current_user


@router.get("/users", response_model=AdminUserListResponse, summary="分页搜索用户")
async def get_all_users(
    q: str = Query("", max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin_user: UserResponse = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    query = db.query(User)
    search = q.strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                User.username.ilike(pattern),
                User.email.ilike(pattern),
                User.full_name.ilike(pattern),
            )
        )
    total = query.count()
    users = (
        query.order_by(User.id.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return AdminUserListResponse(
        items=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/password-reset-requests",
    response_model=list[AdminPasswordResetRequestResponse],
    summary="查看待处理的密码找回申请",
)
async def get_password_reset_requests(
    admin_user: UserResponse = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(PasswordResetRequest, User)
        .join(User, User.id == PasswordResetRequest.user_id)
        .filter(PasswordResetRequest.status.in_(("pending", "sent", "expired")))
        .order_by(PasswordResetRequest.requested_at.desc())
        .limit(100)
        .all()
    )
    return [
        AdminPasswordResetRequestResponse(
            id=request.id,
            user_id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            status=request.status,
            requested_at=request.requested_at,
            expires_at=request.expires_at,
        )
        for request, user in rows
    ]
def get_managed_user(user_id: int, db: Session) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    return user


@router.patch("/users/{user_id}/status", response_model=UserResponse, summary="启用或停用账号")
async def set_user_status(
    user_id: int,
    payload: AdminAccountStatusUpdate,
    admin_user: UserResponse = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    if user_id == admin_user.id and not payload.is_active:
        raise HTTPException(status_code=400, detail="不能停用自己的管理员账号")
    user = get_managed_user(user_id, db)
    user.is_active = payload.is_active
    db.commit()
    if not payload.is_active:
        UserService(db).revoke_all_sessions(user_id, detail="account_disabled")
    db.refresh(user)
    return UserResponse.model_validate(user)


@router.patch("/users/{user_id}/role", response_model=UserResponse, summary="设置管理员权限")
async def set_user_role(
    user_id: int,
    payload: AdminAccountRoleUpdate,
    admin_user: UserResponse = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    if user_id == admin_user.id and not payload.is_admin:
        raise HTTPException(status_code=400, detail="不能撤销自己的管理员权限")
    user = get_managed_user(user_id, db)
    user.is_admin = payload.is_admin
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


@router.post("/users/{user_id}/reset-password", summary="管理员重置用户密码")
async def reset_user_password(
    user_id: int,
    payload: AdminPasswordReset,
    admin_user: UserResponse = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    if user_id == admin_user.id:
        raise HTTPException(status_code=400, detail="请在个人设置中修改自己的密码")
    get_managed_user(user_id, db)
    try:
        UserService(db).reset_password_by_admin(user_id, payload.new_password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"message": "密码已重置"}


@router.delete("/users/{user_id}", summary="永久删除账号")
async def delete_user(
    user_id: int,
    admin_user: UserResponse = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    if user_id == admin_user.id:
        raise HTTPException(status_code=400, detail="不能删除当前登录的管理员账号")
    get_managed_user(user_id, db)
    UserService(db).delete_user_by_admin(user_id)
    return {"message": "账号已永久删除"}
