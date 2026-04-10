from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    ready: bool
    model: str
    base_url: str


class HomeExplainRequest(BaseModel):
    stage: str = Field(..., description="患者当前阶段")
    title: str = Field(..., description="首页主标题")
    summary: str = Field(..., description="首页说明")
    next_step: str = Field(..., description="当前最重要的任务")
    todo_titles: list[str] = Field(default_factory=list, description="首页待办标题列表")
    alert_titles: list[str] = Field(default_factory=list, description="首页高危提醒标题列表")


class HomeExplainResponse(BaseModel):
    summary: str
    next_actions: list[str] = Field(default_factory=list)
    risk_tip: str
    follow_up_question: str
    disclaimer: str = "AI 仅用于流程解释和信息梳理，不能替代医生诊断与处方。"


class EducationSummaryRequest(BaseModel):
    article_id: str
    title: str
    summary: str
    stage: str
    category: str
    dept: str
    sections: list[str] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)


class EducationSummaryResponse(BaseModel):
    plain_summary: str
    must_know: list[str] = Field(default_factory=list)
    family_tip: str
    disclaimer: str = "AI 总结仅用于帮助理解宣教内容，具体诊疗请以医生和护士指导为准。"


class EducationQaRequest(BaseModel):
    article_id: str
    title: str
    summary: str
    stage: str
    category: str
    dept: str
    sections: list[str] = Field(default_factory=list)
    tips: list[str] = Field(default_factory=list)
    question: str


class EducationQaResponse(BaseModel):
    answer: str
    next_action: str
    risk_warning: str
    disclaimer: str = "AI 问答仅作宣教辅助，不替代医生面对面评估。"
