# 버킷 https://console.cloud.google.com/storage/browser?project=whather-agent&supportedpurview=project&prefix=&forceOnBucketsSortingFiltering=true&bucketType=live
# 로그 https://console.cloud.google.com/logs/query?project=whather-agent
# 엔진 https://console.cloud.google.com/vertex-ai/agents/agent-engines?project=whather-agent
# -----------------------------
# 환경변수(.env) 로드
# -----------------------------
import dotenv

dotenv.load_dotenv()  # .env 파일의 환경 변수를 현재 프로세스 환경에 로드


# -----------------------------
# Google Vertex AI 및 ADK 관련 라이브러리 임포트
# -----------------------------
import os
import vertexai
import vertexai.agent_engines
from vertexai.preview import reasoning_engines
from travel_advisor_agent.agent import travel_advisor_agent  # 우리가 만든 에이전트 불러오기


# -----------------------------
# 프로젝트 환경 설정
# -----------------------------
PROJECT_ID = "whather-agent"     # Vertex AI 프로젝트 ID
LOCATION = "asia-northeast1"                # 리전 설정
BUCKET = "gs://sam-awesome-weather-agent"    # GCS 스테이징 버킷 경로


# -----------------------------
# Vertex AI 초기화
# -----------------------------
vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=BUCKET,
)


# -----------------------------
# ADK 기반 Reasoning Engine 앱 생성
# -----------------------------
app = reasoning_engines.AdkApp(
    agent=travel_advisor_agent,   # 실제 동작할 에이전트 인스턴스
    enable_tracing=True,          # 실행 추적(Tracing) 활성화
)


# -----------------------------
# Vertex AI Agent Engine으로 원격 배포
# -----------------------------
remote_app = vertexai.agent_engines.create(
    display_name="Travel Advisor Agent",        # Vertex AI 콘솔에서 표시될 이름
    agent_engine=app,                           # 로컬에서 생성한 ADK 앱 연결
    requirements=[
        "google-cloud-aiplatform[adk,agent_engines]",  # 필수 종속 패키지
        "litellm",
    ],
    extra_packages=["travel_advisor_agent"],    # 추가로 포함할 사용자 정의 패키지
    env_vars={                                  # 런타임 환경 변수
        "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY"),  # OpenAI API 키 로드
    },
)
