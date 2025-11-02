from google.adk.agents import Agent, LoopAgent
from google.adk.models.lite_llm import LiteLlm
from .prompt import (
    EMAIL_OPTIMIZER_DESCRIPTION,          # 이메일 전체 정제 팀 설명(한국어 번역된 상수)
    TONE_STYLIST_DESCRIPTION,             # 톤 스타일리스트 설명(한국어 번역된 상수)
    CLARITY_EDITOR_DESCRIPTION,           # 명확성 편집자 설명(한국어 번역된 상수)
    LITERARY_CRITIC_DESCRIPTION,          # 문학 평론가(최종 검토자) 설명(한국어 번역된 상수)
    EMAIL_SYNTHESIZER_DESCRIPTION,        # 이메일 종합 작성자 설명(한국어 번역된 상수)
    PERSUASION_STRATEGIST_DESCRIPTION,    # 설득 전략가 설명(한국어 번역된 상수)
    TONE_STYLIST_INSTRUCTION,             # 톤 스타일리스트 지침(한국어 번역된 상수)
    CLARITY_EDITOR_INSTRUCTION,           # 명확성 편집자 지침(한국어 번역된 상수)
    LITERARY_CRITIC_INSTRUCTION,          # 문학 평론가(최종 검토자) 지침(한국어 번역된 상수)
    EMAIL_SYNTHESIZER_INSTRUCTION,        # 이메일 종합 작성자 지침(한국어 번역된 상수)
    PERSUASION_STRATEGIST_INSTRUCTION,    # 설득 전략가 지침(한국어 번역된 상수)
)
from google.adk.tools.tool_context import ToolContext

# 모델 설정:
# - LiteLlm 래퍼를 통해 "openai/gpt-4o"를 사용합니다.
# - 실제 배포 환경에서는 조직 정책/비용/성능에 맞는 모델로 교체 가능합니다.
MODEL = LiteLlm(model="openai/gpt-4o")

# 1) 명확성 편집 에이전트:
# - 역할: 초안에서 모호성/중복 제거, 문장 단순화, 직설화
# - 입력: 이메일 초안(또는 이전 단계 출력)
# - 출력 키: "clarity_output" — 이후 에이전트들이 참조
clarity_agent = Agent(
    name="ClarityEditorAgent",
    description=CLARITY_EDITOR_DESCRIPTION,      # 한국어 번역된 설명 문자열
    instruction=CLARITY_EDITOR_INSTRUCTION,      # 한국어 번역된 지침 문자열
    output_key="clarity_output",
    model=MODEL,
)

# 2) 톤 스타일리스트 에이전트:
# - 역할: 명확성 개선본을 바탕으로 톤/전문성/공감도 향상
# - 입력: clarity_output
# - 출력 키: "tone_output"
tone_stylist_agent = Agent(
    name="ToneStylistAgent",
    description=TONE_STYLIST_DESCRIPTION,        # 한국어 번역된 설명 문자열
    instruction=TONE_STYLIST_INSTRUCTION,        # 한국어 번역된 지침 문자열
    output_key="tone_output",
    model=MODEL,
)

# 3) 설득 전략가 에이전트:
# - 역할: CTA 강화, 논리 구조 개선, 혜택 강조, 수동/약한 표현 제거
# - 입력: tone_output
# - 출력 키: "persuasion_output"
persuation_agent = Agent(
    name="PersuationAgent",
    description=PERSUASION_STRATEGIST_DESCRIPTION,   # 한국어 번역된 설명 문자열
    instruction=PERSUASION_STRATEGIST_INSTRUCTION,   # 한국어 번역된 지침 문자열
    output_key="persuasion_output",
    model=MODEL,
)

# 4) 이메일 종합 작성 에이전트:
# - 역할: 명확성/톤/설득 3개 버전의 장점을 통합하여 일관된 최종 초안 생성
# - 입력: clarity_output, tone_output, persuasion_output
# - 출력 키: "synthesized_output"
email_synthesizer_agent = Agent(
    name="EmailSynthesizerAgent",
    description=EMAIL_SYNTHESIZER_DESCRIPTION,       # 한국어 번역된 설명 문자열
    instruction=EMAIL_SYNTHESIZER_INSTRUCTION,       # 한국어 번역된 지침 문자열
    output_key="synthesized_output",
    model=MODEL,
)

# 최종 승인(에스컬레이션) 도구:
# - 문학 평론가(최종 검토자)가 "전문적으로 충분히 사용 가능"하다고 판단한 시점에만 호출
# - ToolContext 내부의 actions.escalate 플래그를 True로 설정하여 상위 워크플로우에 신호
async def escalate_email_complete(tool_context: ToolContext):
    """
    이 도구는 이메일이 최종 사용(배포/전달)에 충분히 적합하다고 판단되었을 때에만 사용하세요.
    """
    tool_context.actions.escalate = True
    return "Email optimization complete."

# 5) 문학 평론가(최종 검토) 에이전트:
# - 역할: synthesized_output에 대해 최종 기준(명확성/흐름/전문 톤/CTA/일관성) 검토
# - 기준 충족 시: escalate_email_complete() 도구를 실제 '호출'
# - 기준 미충족 시: 한 가지 구체적 개선안 제시 → 루프 재실행
literary_critic_agent = Agent(
    name="LiteraryCriticAgent",
    description=LITERARY_CRITIC_DESCRIPTION,         # 한국어 번역된 설명 문자열
    instruction=LITERARY_CRITIC_INSTRUCTION,         # 한국어 번역된 지침 문자열(내부에 도구 호출 규칙 포함)
    tools=[
        escalate_email_complete,                     # '준비 완료'일 때만 호출하도록 지침에 명시
    ],
    model=MODEL,
)

# 상위 루프 에이전트(오케스트레이터):
# - 순서: 명확성 → 톤 → 설득 → 종합 → 최종 검토
# - max_iterations: 품질 기준 충족 전까지 최대 반복 횟수(무한 루프 방지)
# - description: 한국어 번역된 팀 설명(전체 품질 개선 목적)
email_refiner_agent = LoopAgent(
    name="EmailRefinerAgent",
    max_iterations=50,                               # 안전 가드레일: 과도한 반복 방지
    description=EMAIL_OPTIMIZER_DESCRIPTION,         # 한국어 번역된 설명 문자열
    sub_agents=[
        clarity_agent,
        tone_stylist_agent,
        persuation_agent,
        email_synthesizer_agent,
        literary_critic_agent,
    ],
)

# 루트 에이전트:
# - 외부에서 호출 시 이 에이전트를 실행하면 전체 서브 파이프라인이 순서대로 동작
root_agent = email_refiner_agent
