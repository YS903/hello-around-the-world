import streamlit as st
from app_pages.common import set_page_title

set_page_title("📖 How to Use This App")

VIDEO_TOUR_URL = "https://youtu.be/tzvBotaZuik?si=A-lV07du45hqapxc"

with st.container(border=True):
    st.subheader("🎬 Video Tour")
    st.write("앱의 주요 학습 메뉴와 기능을 먼저 영상으로 가볍게 살펴보세요.")
    st.video(VIDEO_TOUR_URL)

steps = [
    (
        "STEP 1. 🗂️ Vocabulary",
        "단어 목록에서 뜻과 예문을 확인하고 발음을 들어 보세요. Meaning Test에서는 영어 단어의 뜻을 선택하고, Spelling Test에서는 발음을 듣고 철자를 입력하세요.",
        "app_pages/vocabulary.py",
        "Vocabulary 학습하기 →"
    ),
    (
        "STEP 2. 🌍 Reading",
        "Scene 1부터 Scene 6까지 이야기를 읽어 보세요. 그림을 보고 내용을 예상한 후 전체 듣기와 문장별 듣기를 활용하세요. 이해하기 어려운 문장은 번역을 확인할 수 있어요. 각 장면을 공부한 후 학습 완료 버튼을 누르고 독해 퀴즈를 풀어 보세요.",
        "app_pages/reading.py",
        "Reading 학습하기 →"
    ),
    (
        "STEP 3. ✏️ Grammar",
        "3인칭 단수 현재형과 명령문, Let’s 표현의 규칙을 공부하세요. 빈칸 채우기, 선택형, 문장 배열 문제를 풀어 보세요.",
        "app_pages/grammar.py",
        "Grammar 학습하기 →"
    ),
    (
        "STEP 4. 💌 Guestbook",
        "가장 기억에 남는 인사 문화와 오늘 배운 표현을 기록해 보세요. 예: I like the wai. It shows respect.",
        "app_pages/guestbook.py",
        "Guestbook 바로가기 →"
    ),
]

for i, (title, body, page, button_text) in enumerate(steps):
    with st.container(border=True):
        st.subheader(title)
        st.write(body)

        if st.button(button_text, key=f"instruction_{i}",
                     use_container_width=True):
            st.switch_page(page)

with st.container(border=True):
    st.subheader("💡 Quiz Rules")
    st.write(
        "정답이면 해설을 확인할 수 있어요. 첫 번째 오답에는 힌트가 제공되고, "
        "두 번째 오답에는 정답과 해설이 제공돼요. "
        "퀴즈가 끝나면 틀렸던 문제만 다시 풀 수 있어요."
    )

st.markdown("---")

if st.button("🏠 홈으로 돌아가기", use_container_width=True):
    st.switch_page("app_pages/home.py")
