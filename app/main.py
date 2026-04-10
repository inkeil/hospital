from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.models import (
    EducationQaRequest,
    EducationQaResponse,
    EducationSummaryRequest,
    EducationSummaryResponse,
    HealthResponse,
    HomeExplainRequest,
    HomeExplainResponse,
)
from app.services.deepseek_client import DeepSeekService
from app.biz_api import router as biz_router


settings = get_settings()
ai_service = DeepSeekService(settings)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="用于医院陪诊前端调用的 AI 解释与宣教辅助网关。",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allow_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 业务接口：身份、病床、医护发提醒、未读与推送注册（字段定义见 app/biz_models.py）
app.include_router(biz_router, prefix=settings.api_prefix)


def _raise_ai_error(exc: Exception) -> None:
    # 统一收口错误，避免前端直接看到底层异常细节。
    if isinstance(exc, RuntimeError):
        raise HTTPException(status_code=503, detail=str(exc))
    raise HTTPException(status_code=502, detail=f"AI 服务调用失败：{exc}")


@app.get("/")
def read_root() -> dict:
    return {
        "message": "医院陪诊 AI 网关已启动",
        "health_url": "/health",
        "api_prefix": settings.api_prefix,
    }


@app.get("/health", response_model=HealthResponse)
def read_health() -> HealthResponse:
    return HealthResponse(
        status="ok" if ai_service.is_configured else "missing_key",
        ready=ai_service.is_configured,
        model=settings.deepseek_model,
        base_url=settings.deepseek_base_url,
    )


@app.post(
    f"{settings.api_prefix}/ai/home-explain",
    response_model=HomeExplainResponse,
)
def explain_home(payload: HomeExplainRequest) -> HomeExplainResponse:
    try:
        return ai_service.explain_home_task(payload)
    except Exception as exc:
        _raise_ai_error(exc)


@app.post(
    f"{settings.api_prefix}/ai/education-summary",
    response_model=EducationSummaryResponse,
)
def summarize_education(
    payload: EducationSummaryRequest,
) -> EducationSummaryResponse:
    try:
        return ai_service.summarize_education(payload)
    except Exception as exc:
        _raise_ai_error(exc)


@app.post(
    f"{settings.api_prefix}/ai/education-qa",
    response_model=EducationQaResponse,
)
def answer_education_question(
    payload: EducationQaRequest,
) -> EducationQaResponse:
    try:
        return ai_service.answer_education_question(payload)
    except Exception as exc:
        _raise_ai_error(exc)
