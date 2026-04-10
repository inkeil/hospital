"""
业务侧接口数据模型（供前端对齐字段类型与含义）。
与 AI 路由分离，前缀统一为 /api/v1/biz 。
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class UserRole(str, Enum):
    """小程序/App 共用身份枚举。"""

    patient = "patient"
    companion = "companion"
    staff = "staff"


class ReminderCategory(str, Enum):
    """医护下发事项提醒的大类，对应反馈中的检验/检查/用药/治疗/手术/时间。"""

    lab = "lab"  # 检验
    exam = "exam"  # 检查
    drug = "drug"  # 用药
    therapy = "therapy"  # 治疗
    surgery = "surgery"  # 手术
    schedule = "schedule"  # 时间/日程类


# ---------- 用户与病床 ----------


class MeProfileResponse(BaseModel):
    """当前会话用户档案（演示环境无鉴权，用请求头 X-Mock-User 区分演示账号）。"""

    role: UserRole = Field(description="当前身份：patient 患者 | companion 陪护 | staff 医护")
    bed_id: Optional[str] = Field(default=None, description="已绑定病床号，如 心内一-12床；医护端可为空")
    ward_code: str = Field(default="ward-demo-01", description="病区编码，用于医护端过滤在院列表")
    display_name: str = Field(default="演示用户", description="展示用姓名")


class SetRoleRequest(BaseModel):
    role: UserRole = Field(description="要切换的身份")


class BindBedRequest(BaseModel):
    bed_id: str = Field(min_length=1, max_length=64, description="病床号，与 HIS 床维一致，换人只改关联不换床号")


class BindBedResponse(BaseModel):
    bed_id: str
    ward_code: str


# ---------- 消息未读 ----------


class UnreadCountResponse(BaseModel):
    """用于 Tab 角标与 App 桌面角标同步。"""

    unread_total: int = Field(ge=0, description="患者/陪护端未读提醒总数")
    messages_tab_badge: str = Field(
        default="",
        description="直接用于 Tab 展示：空字符串表示无角标，否则为数字字符串如 '3'",
    )


# ---------- 医护：在院床位列表 ----------


class StaffBedItem(BaseModel):
    """在院床位一行；床号为稳定主键，患者信息随入院变化。"""

    bed_id: str = Field(description="病床号，唯一稳定标识")
    patient_name: str = Field(description="当前床位患者姓名")
    gender_age: str = Field(default="", description="如 女/72岁")
    admit_day: str = Field(default="", description="入院日展示文案")
    ward_code: str = Field(description="所属病区")


class StaffBedListResponse(BaseModel):
    items: list[StaffBedItem]


# ---------- 医护：下发提醒 ----------


class StaffReminderCreateRequest(BaseModel):
    """医护向指定床位患者发送事项提醒。"""

    bed_id: str = Field(description="目标病床号")
    category: ReminderCategory = Field(description="提醒大类")
    title: str = Field(min_length=1, max_length=120, description="短标题，用于通知栏/列表")
    content: str = Field(default="", max_length=2000, description="详细说明")
    remind_at: Optional[str] = Field(
        default=None,
        description="计划提醒时间，ISO8601 或展示用字符串，可选",
    )


class StaffReminderCreateResponse(BaseModel):
    id: str = Field(description="提醒业务主键，可用于深度链接打开详情")
    ok: bool = True


# ---------- 患者：设备推送注册（App 站外红点） ----------


class PushDeviceRegisterRequest(BaseModel):
    """App 端上报推送 clientId，便于服务端下发通知与角标。"""

    platform: str = Field(description="如 ios | android")
    client_id: str = Field(description="UniPush 或厂商通道返回的客户端标识")


class PushDeviceRegisterResponse(BaseModel):
    ok: bool = True
