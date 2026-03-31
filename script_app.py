import streamlit as st
from google import genai
import json

# --- 1. 페이지 설정 및 제목 ---
st.set_page_config(page_title="AI 유튜브 대본 생성기", layout="wide")
st.title("🎥 AI 유튜브 쇼츠 대본 메이커")
st.subheader("뉴스 기사만 넣으면 대본과 프롬프트가 뚝딱!")

# --- 2. API 설정 (사용자 키 입력 받기) ---
# 보안을 위해 화면에서 직접 입력받거나 미리 지정할 수 있습니다.
# 코드에 직접 적지 않고, 클라우드 설정값에서 불러옵니다.
API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

# --- 3. 비즈니스 로직 (기존 함수 그대로 사용) ---
def create_script_from_news(news_text):
    instruction = f"""
    뉴스 내용을 바탕으로 유튜브 쇼츠 대본을 작성하세요.
    결과는 반드시 JSON 형식으로만 출력할 것.
    형식 예시: 
    {{
        "title": "영상 제목",
        "scenes": [
            {{ "scene_number": 1, "script": "나레이션 내용", "image_prompt": "영문 이미지 프롬프트" }}
        ]
    }}
    뉴스 내용: {news_text}
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=instruction,
        config={'response_mime_type': 'application/json'}
    )
    return response.text

# --- 4. 웹 UI 구성 ---
# 입력창
news_input = st.text_area("분석할 뉴스 기사를 입력하세요:", height=200, 
                          placeholder="여기에 뉴스 텍스트를 복사해서 붙여넣으세요...")

if st.button("대본 생성하기 🚀"):
    if news_input:
        with st.spinner("AI가 분석 중입니다... 잠시만 기다려주세요."):
            try:
                # 대본 생성 로직 호출
                raw_result = create_script_from_news(news_input)
                script_data = json.loads(raw_result)

                # 화면 출력부
                st.success("✅ 대본 생성이 완료되었습니다!")
                st.header(f"🎬 제목: {script_data.get('title')}")

                # 장면별 카드(Card) 형태로 출력
                for scene in script_data['scenes']:
                    with st.expander(f"📍 장면 {scene['scene_number']}"):
                        st.write(f"**🗣️ 나레이션:** {scene['script']}")
                        st.info(f"**🎨 이미지 프롬프트:** {scene['image_prompt']}")
                
            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
    else:
        st.warning("뉴스 내용을 입력해주세요!")