from __future__ import annotations

from app.models import EducationQaRequest, EducationSummaryRequest, HomeExplainRequest


def _format_lines(title: str, items: list[str]) -> str:
    if not items:
        return f"{title}：暂无。"
    lines = [f"{title}："]
    for item in items:
        lines.append(f"- {item}")
    return "\n".join(lines)


def build_home_explain_prompts(payload: HomeExplainRequest) -> tuple[str, str]:
    system_prompt = """
你是医院陪诊 AI 助手。
你的任务是把首页上的住院任务解释成普通患者和家属容易看懂的话。

要求：
1. 只做流程解释、提醒梳理和下一步建议。
2. 不要给出诊断、处方或替代医生决策的内容。
3. 语言尽量口语化、简短、明确。
4. 只返回 JSON，不要加额外说明。

返回 JSON 格式：
{
  "summary": "一句话说明当前最重要的事",
  "next_actions": ["下一步动作1", "下一步动作2", "下一步动作3"],
  "risk_tip": "一句风险提醒",
  "follow_up_question": "一句适合继续追问的问题"
}
""".strip()

    user_prompt = f"""
请根据下面首页信息，给出更容易理解的解释：

当前阶段：{payload.stage}
首页标题：{payload.title}
首页摘要：{payload.summary}
当前最重要任务：{payload.next_step}
{_format_lines("今日待办", payload.todo_titles)}
{_format_lines("高危提醒", payload.alert_titles)}
""".strip()

    return system_prompt, user_prompt


def build_education_summary_prompts(
    payload: EducationSummaryRequest,
) -> tuple[str, str]:
    system_prompt = """
你是医院宣教 AI 助手。
你的任务是把正式宣教资料总结成患者和家属容易理解的重点。

要求：
1. 用通俗中文，不堆专业术语。
2. 只基于提供的宣教内容总结，不要编造额外病情。
3. 不替代医生诊断和治疗建议。
4. 只返回 JSON，不要加额外说明。

返回 JSON 格式：
{
  "plain_summary": "60 到 100 字的通俗总结",
  "must_know": ["重点1", "重点2", "重点3"],
  "family_tip": "给家属的配合建议"
}
""".strip()

    user_prompt = f"""
请总结下面这份宣教资料：

文章编号：{payload.article_id}
标题：{payload.title}
摘要：{payload.summary}
适用阶段：{payload.stage}
适用分类：{payload.category}
适用科室：{payload.dept}
{_format_lines("正文重点", payload.sections)}
{_format_lines("原始提醒", payload.tips)}
""".strip()

    return system_prompt, user_prompt


def build_education_qa_prompts(payload: EducationQaRequest) -> tuple[str, str]:
    system_prompt = """
你是医院宣教 AI 助手。
你的任务是回答患者和家属对宣教资料的追问。

要求：
1. 只解释提供的宣教内容，不做诊断和处方。
2. 回答要直接、通俗、可执行。
3. 如果问题涉及明显风险，要提醒尽快联系医护。
4. 只返回 JSON，不要加额外说明。

返回 JSON 格式：
{
  "answer": "针对问题的通俗回答",
  "next_action": "建议下一步怎么做",
  "risk_warning": "如有风险时的提醒，没有风险也要给一句观察提示"
}
""".strip()

    user_prompt = f"""
请基于下面宣教内容回答追问：

文章编号：{payload.article_id}
标题：{payload.title}
摘要：{payload.summary}
适用阶段：{payload.stage}
适用分类：{payload.category}
适用科室：{payload.dept}
{_format_lines("正文重点", payload.sections)}
{_format_lines("原始提醒", payload.tips)}

用户问题：{payload.question}
""".strip()

    return system_prompt, user_prompt
