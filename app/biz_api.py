"""
业务 REST 接口（角色、病床、医护发提醒、未读数、推送注册）。
演示实现：内存存储，生产环境请替换为数据库与真实鉴权。
"""

from __future__ import annotations

import uuid
from typing import Any, Optional

from fastapi import APIRouter, Header, HTTPException

from app.biz_models import (
    BindBedRequest,
    BindBedResponse,
    MeProfileResponse,
    PushDeviceRegisterRequest,
    PushDeviceRegisterResponse,
    SetRoleRequest,
    StaffBedItem,
    StaffBedListResponse,
    StaffReminderCreateRequest,
    StaffReminderCreateResponse,
    UnreadCountResponse,
    UserRole,
)

router = APIRouter(prefix="/biz", tags=["biz"])

# ---------- 演示用内存态（单进程有效） ----------

_demo_profiles: dict[str, dict[str, Any]] = {
    "patient": {
        "role": UserRole.patient,
        "bed_id": "心内一病区-12床",
        "ward_code": "ward-cardiology-01",
        "display_name": "王阿姨",
    },
    "companion": {
        "role": UserRole.companion,
        "bed_id": "心内一病区-12床",
        "ward_code": "ward-cardiology-01",
        "display_name": "家属账号",
    },
    "staff": {
        "role": UserRole.staff,
        "bed_id": None,
        "ward_code": "ward-cardiology-01",
        "display_name": "李护士（演示）",
    },
}

# 未读数按 mock 用户维度
_unread_by_user: dict[str, int] = {
    "patient": 3,
    "companion": 2,
    "staff": 0,
}

_mock_beds: list[dict[str, str]] = [
    {
        "bed_id": "心内一病区-12床",
        "patient_name": "王阿姨",
        "gender_age": "女 / 72岁",
        "admit_day": "入院第 2 天",
        "ward_code": "ward-cardiology-01",
    },
    {
        "bed_id": "心内一病区-05床",
        "patient_name": "张叔叔",
        "gender_age": "男 / 65岁",
        "admit_day": "入院第 1 天",
        "ward_code": "ward-cardiology-01",
    },
    {
        "bed_id": "心内一病区-08床",
        "patient_name": "刘师傅",
        "gender_age": "男 / 58岁",
        "admit_day": "入院第 4 天",
        "ward_code": "ward-cardiology-01",
    },
]

_push_clients: list[dict[str, str]] = []


def _resolve_mock_user(x_mock_user: Optional[str]) -> str:
    key = (x_mock_user or "patient").strip().lower()
    if key not in _demo_profiles:
        return "patient"
    return key


def _badge_str(n: int) -> str:
    if n <= 0:
        return ""
    return str(n) if n < 100 else "99+"


@router.get(
    "/me/profile",
    response_model=MeProfileResponse,
    summary="当前用户档案（含身份与绑定病床）",
)
def get_me_profile(
    x_mock_user: Optional[str] = Header(default=None, description="演示头：patient | companion | staff"),
) -> MeProfileResponse:
    u = _resolve_mock_user(x_mock_user)
    raw = _demo_profiles[u]
    return MeProfileResponse(
        role=raw["role"],
        bed_id=raw.get("bed_id"),
        ward_code=raw.get("ward_code", "ward-demo-01"),
        display_name=raw.get("display_name", "演示用户"),
    )


@router.put(
    "/me/role",
    response_model=MeProfileResponse,
    summary="切换身份（患者/陪护/医护）",
)
def set_me_role(
    body: SetRoleRequest,
    x_mock_user: Optional[str] = Header(default=None),
) -> MeProfileResponse:
    u = _resolve_mock_user(x_mock_user)
    raw = _demo_profiles[u].copy()
    raw["role"] = body.role
    _demo_profiles[u] = raw
    return MeProfileResponse(
        role=body.role,
        bed_id=raw.get("bed_id"),
        ward_code=raw.get("ward_code", "ward-demo-01"),
        display_name=raw.get("display_name", "演示用户"),
    )


@router.put(
    "/me/bed",
    response_model=BindBedResponse,
    summary="患者/陪护绑定病床号",
)
def bind_bed(
    body: BindBedRequest,
    x_mock_user: Optional[str] = Header(default=None),
) -> BindBedResponse:
    u = _resolve_mock_user(x_mock_user)
    if _demo_profiles[u]["role"] == UserRole.staff:
        raise HTTPException(status_code=400, detail="医护端无需绑定病床")
    raw = _demo_profiles[u].copy()
    raw["bed_id"] = body.bed_id
    _demo_profiles[u] = raw
    return BindBedResponse(bed_id=body.bed_id, ward_code=raw.get("ward_code", "ward-demo-01"))


@router.get(
    "/messages/unread-count",
    response_model=UnreadCountResponse,
    summary="未读提醒数量（Tab 角标 / App 角标）",
)
def get_unread_count(
    x_mock_user: Optional[str] = Header(default=None),
) -> UnreadCountResponse:
    u = _resolve_mock_user(x_mock_user)
    n = int(_unread_by_user.get(u, 0))
    return UnreadCountResponse(unread_total=n, messages_tab_badge=_badge_str(n))


@router.post(
    "/messages/mock-read-all",
    response_model=UnreadCountResponse,
    summary="演示：清空未读（患者端进入消息中心后可调用）",
)
def mock_read_all(
    x_mock_user: Optional[str] = Header(default=None),
) -> UnreadCountResponse:
    u = _resolve_mock_user(x_mock_user)
    _unread_by_user[u] = 0
    return UnreadCountResponse(unread_total=0, messages_tab_badge="")


@router.get(
    "/staff/beds",
    response_model=StaffBedListResponse,
    summary="医护端：权限范围内在院床位列表",
)
def list_staff_beds(
    x_mock_user: Optional[str] = Header(default=None),
) -> StaffBedListResponse:
    u = _resolve_mock_user(x_mock_user)
    prof = _demo_profiles[u]
    if prof["role"] != UserRole.staff:
        raise HTTPException(status_code=403, detail="仅医护端可查看在院列表")
    ward = prof.get("ward_code") or "ward-cardiology-01"
    items = [
        StaffBedItem(
            bed_id=b["bed_id"],
            patient_name=b["patient_name"],
            gender_age=b["gender_age"],
            admit_day=b["admit_day"],
            ward_code=b["ward_code"],
        )
        for b in _mock_beds
        if b["ward_code"] == ward
    ]
    return StaffBedListResponse(items=items)


@router.post(
    "/staff/reminders",
    response_model=StaffReminderCreateResponse,
    summary="医护端：向某床患者发送事项提醒",
)
def create_staff_reminder(
    body: StaffReminderCreateRequest,
    x_mock_user: Optional[str] = Header(default=None),
) -> StaffReminderCreateResponse:
    u = _resolve_mock_user(x_mock_user)
    if _demo_profiles[u]["role"] != UserRole.staff:
        raise HTTPException(status_code=403, detail="仅医护可发送提醒")
    # 演示：给患者 mock 用户增加未读
    for key, prof in _demo_profiles.items():
        if prof.get("role") in (UserRole.patient, UserRole.companion):
            if prof.get("bed_id") == body.bed_id:
                _unread_by_user[key] = int(_unread_by_user.get(key, 0)) + 1
    rid = f"rem-{uuid.uuid4().hex[:12]}"
    return StaffReminderCreateResponse(id=rid, ok=True)


@router.post(
    "/push/register",
    response_model=PushDeviceRegisterResponse,
    summary="App 端注册推送 clientId（站外通知与角标）",
)
def register_push_device(
    body: PushDeviceRegisterRequest,
    x_mock_user: Optional[str] = Header(default=None),
) -> PushDeviceRegisterResponse:
    _push_clients.append(
        {
            "user": _resolve_mock_user(x_mock_user),
            "platform": body.platform,
            "client_id": body.client_id,
        }
    )
    return PushDeviceRegisterResponse(ok=True)
