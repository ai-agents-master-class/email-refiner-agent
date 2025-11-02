# google.adk의 Agent와 LiteLlm 모듈을 불러옴
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# 프롬프트(에이전트 설명 및 지침) 불러오기
from .prompt import (
    TRAVEL_ADVISOR_DESCRIPTION,
    TRAVEL_ADVISOR_INSTRUCTION,
)

# ToolContext는 각 툴 호출 시 상태(Context)를 전달하기 위한 객체
from google.adk.tools.tool_context import ToolContext

# LLM 모델 정의 (openai/gpt-4o 사용)
MODEL = LiteLlm(model="openai/gpt-4o")


# -----------------------------
# 날씨 조회 툴 (더미 데이터 반환)
# -----------------------------
async def get_weather(tool_context: ToolContext, location: str):
    """특정 지역의 현재 날씨 정보를 가져옵니다."""
    # 임시 구현 - 실제 API 호출 대신 mock 데이터 반환
    return {
        "location": location,
        "temperature": "22°C",
        "condition": "Partly cloudy",
        "humidity": "65%",
        "wind": "12 km/h",
        "forecast": "Mild weather with occasional clouds expected throughout the day",
    }


# -----------------------------
# 환율 변환 툴 (더미 데이터 반환)
# -----------------------------
async def get_exchange_rate(
    tool_context: ToolContext, from_currency: str, to_currency: str, amount: float
):
    """두 통화 간의 환율 정보를 가져옵니다.
    Args는 항상 from_currency str, to_currency str, amount float 이어야 합니다.
    """
    # 임시 구현 - 실제 환율 대신 mock 데이터 반환
    mock_rates = {
        ("USD", "EUR"): 0.92,
        ("USD", "GBP"): 0.79,
        ("USD", "JPY"): 149.50,
        ("USD", "KRW"): 1325.00,
        ("EUR", "USD"): 1.09,
        ("EUR", "GBP"): 0.86,
        ("GBP", "USD"): 1.27,
        ("JPY", "USD"): 0.0067,
        ("KRW", "USD"): 0.00075,
    }

    # 환율 계산
    rate = mock_rates.get((from_currency, to_currency), 1.0)
    converted_amount = amount * rate

    return {
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": amount,
        "exchange_rate": rate,
        "converted_amount": converted_amount,
        "timestamp": "2024-03-15 10:30:00 UTC",
    }


# -----------------------------
# 지역 명소 조회 툴 (더미 데이터 반환)
# -----------------------------
async def get_local_attractions(
    tool_context: ToolContext, location: str, category: str = "all"
):
    """특정 지역의 인기 명소 및 관광지를 가져옵니다."""
    # 임시 구현 - 실제 데이터 대신 mock 데이터 반환
    attractions = {
        "Paris": [
            {
                "name": "Eiffel Tower",
                "type": "landmark",
                "rating": 4.8,
                "description": "Iconic iron lattice tower",
            },
            {
                "name": "Louvre Museum",
                "type": "museum",
                "rating": 4.7,
                "description": "World's largest art museum",
            },
            {
                "name": "Arc de Triomphe",
                "type": "monument",
                "rating": 4.6,
                "description": "Historic triumphal arch",
            },
            {
                "name": "Notre-Dame",
                "type": "cathedral",
                "rating": 4.5,
                "description": "Medieval Catholic cathedral",
            },
            {
                "name": "Sacré-Cœur",
                "type": "basilica",
                "rating": 4.4,
                "description": "Romano-Byzantine basilica",
            },
        ],
        "Tokyo": [
            {
                "name": "Tokyo Tower",
                "type": "landmark",
                "rating": 4.5,
                "description": "Communications and observation tower",
            },
            {
                "name": "Senso-ji",
                "type": "temple",
                "rating": 4.6,
                "description": "Ancient Buddhist temple",
            },
            {
                "name": "Shibuya Crossing",
                "type": "landmark",
                "rating": 4.4,
                "description": "Busiest pedestrian crossing",
            },
            {
                "name": "Meiji Shrine",
                "type": "shrine",
                "rating": 4.7,
                "description": "Shinto shrine dedicated to Emperor Meiji",
            },
            {
                "name": "Tokyo Skytree",
                "type": "tower",
                "rating": 4.6,
                "description": "Broadcasting and observation tower",
            },
        ],
        "default": [
            {
                "name": "City Center",
                "type": "area",
                "rating": 4.2,
                "description": "Main downtown area",
            },
            {
                "name": "Historical Museum",
                "type": "museum",
                "rating": 4.3,
                "description": "Local history and culture",
            },
            {
                "name": "Central Park",
                "type": "park",
                "rating": 4.1,
                "description": "Main public park",
            },
            {
                "name": "Old Town",
                "type": "district",
                "rating": 4.4,
                "description": "Historic district with traditional architecture",
            },
            {
                "name": "Local Market",
                "type": "market",
                "rating": 4.0,
                "description": "Traditional local marketplace",
            },
        ],
    }

    # 요청한 도시의 명소 데이터 선택
    location_attractions = attractions.get(location, attractions["default"])

    # category가 'all'이 아니면 해당 유형만 필터링
    if category != "all":
        location_attractions = [
            a for a in location_attractions if a["type"] == category
        ]

    return {
        "location": location,
        "category": category,
        "attractions": location_attractions,
        "total_count": len(location_attractions),
    }


# -----------------------------
# Travel Advisor Agent 정의
# -----------------------------
travel_advisor_agent = Agent(
    name="TravelAdvisorAgent",
    description=TRAVEL_ADVISOR_DESCRIPTION,     # 에이전트 설명
    instruction=TRAVEL_ADVISOR_INSTRUCTION,     # 에이전트의 동작 지침 (아래 한국어 해설 참고)
    tools=[
        get_weather,
        get_exchange_rate,
        get_local_attractions,
    ],
    model=MODEL,
)

# 루트 에이전트로 지정
root_agent = travel_advisor_agent
