from __future__ import annotations

import json
import re

from openai import OpenAI

from app.config import Settings
from app.models import (
    EducationQaRequest,
    EducationQaResponse,
    EducationSummaryRequest,
    EducationSummaryResponse,
    HomeExplainRequest,
    HomeExplainResponse,
)
from app.services.prompt_builder import (
    build_education_qa_prompts,
    build_education_summary_prompts,
    build_home_explain_prompts,
)


class DeepSeekService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client: OpenAI | None = None

    @property
    def is_configured(self) -> bool:
        return len(self.settings.deepseek_api_key) > 0

    def explain_home_task(self, payload: HomeExplainRequest) -> HomeExplainResponse:
        system_prompt, user_prompt = build_home_explain_prompts(payload)
        data = self._chat_json(system_prompt, user_prompt, temperature=0.2, max_tokens=900)
        return HomeExplainResponse(
            summary=self._pick_text(data, "summary", "请先处理当前最重要任务，再依次完成今日待办。"),
            next_actions=self._pick_text_list(
                data,
                "next_actions",
                [
                    "先确认当前最重要任务是否已准备完成。",
                    "再查看高危提醒，避免遗漏风险点。",
                    "如仍不清楚下一步，可联系护士或继续追问。",
                ],
            ),
            risk_tip=self._pick_text(
                data,
                "risk_tip",
                "如出现明显不适或与提醒不一致的情况，请优先联系医护人员。",
            ),
            follow_up_question=self._pick_text(
                data,
                "follow_up_question",
                "如果不明白这项任务为什么重要，可以继续追问。",
            ),
        )

    def summarize_education(
        self, payload: EducationSummaryRequest
    ) -> EducationSummaryResponse:
        system_prompt, user_prompt = build_education_summary_prompts(payload)
        data = self._chat_json(system_prompt, user_prompt, temperature=0.2, max_tokens=1200)
        return EducationSummaryResponse(
            plain_summary=self._pick_text(
                data,
                "plain_summary",
                "这份宣教主要帮助患者和家属快速理解当前阶段该注意什么、该怎么配合。",
            ),
            must_know=self._pick_text_list(
                data,
                "must_know",
                [
                    "先看清当前资料最强调的风险点。",
                    "再结合医嘱确认哪些动作需要立即执行。",
                    "拿不准时优先联系医生或护士确认。",
                ],
            ),
            family_tip=self._pick_text(
                data,
                "family_tip",
                "建议家属同步阅读，并帮助患者记住重点提醒和复诊安排。",
            ),
        )

    def answer_education_question(
        self, payload: EducationQaRequest
    ) -> EducationQaResponse:
        system_prompt, user_prompt = build_education_qa_prompts(payload)
        data = self._chat_json(system_prompt, user_prompt, temperature=0.2, max_tokens=1200)
        return EducationQaResponse(
            answer=self._pick_text(
                data,
                "answer",
                "这条问题需要结合当前宣教内容和医护要求一起判断，建议先按宣教重点执行。",
            ),
            next_action=self._pick_text(
                data,
                "next_action",
                "如果仍不确定，建议先联系护士站或负责医生确认。",
            ),
            risk_warning=self._pick_text(
                data,
                "risk_warning",
                "如出现明显不适、症状加重或和宣教提醒不一致的情况，请及时联系医护。",
            ),
        )

    def _chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> dict:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.settings.deepseek_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content or ""
        return self._parse_json_from_response(content)

    def _get_client(self) -> OpenAI:
        if not self.is_configured:
            raise RuntimeError("未检测到 DEEPSEEK_API_KEY，暂时无法发起真实 AI 调用。")
        if self._client is None:
            self._client = OpenAI(
                api_key=self.settings.deepseek_api_key,
                base_url=self.settings.deepseek_base_url,
                timeout=self.settings.request_timeout_seconds,
            )
        return self._client

    def _parse_json_from_response(self, content: str) -> dict:
        text = (content or "").strip()
        fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if fenced:
            text = fenced.group(1).strip()
        return json.loads(text)

    def _pick_text(self, data: dict, key: str, fallback: str) -> str:
        value = data.get(key)
        if isinstance(value, str):
            cleaned = value.strip()
            if cleaned:
                return cleaned
        return fallback

    def _pick_text_list(self, data: dict, key: str, fallback: list[str]) -> list[str]:
        value = data.get(key)
        if isinstance(value, list):
            result: list[str] = []
            for item in value:
                if isinstance(item, str):
                    cleaned = item.strip()
                    if cleaned:
                        result.append(cleaned)
            if result:
                return result
        return fallback
