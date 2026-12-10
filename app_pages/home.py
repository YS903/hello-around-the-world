
import streamlit as st
from app_pages.common import set_page_title, get_progress, progress_bar

set_page_title("🌍 Hello Around the World!", "Explore cultures. Learn English. Make connections.")

st.markdown("""
<div class="hero">
  <div class="hero-icon">🌎 ✈️</div>
  <h1>Hello Around the World!</h1>
  <p>세계 여러 나라의 친구들은 어떻게 인사할까요?</p>
  <p>하준이와 함께 국제 청소년 캠프로 떠나 봐요!</p>
</div>
""", unsafe_allow_html=True)

st.subheader("🎯 Learning Objectives")

st.markdown("""
<div class="rule">
다양한 나라의 인사말과 인사문화를 이해하고 관련 영어표현을 실제 의사소통에 활용할 수 있다.
</div>
1. 여러 나라의 인사말과 관련 영어 어휘의 의미를 이해할 수 있다.
2. 본문을 읽고 나라별 인사 문화의 특징을 파악할 수 있다.
3. 본문에 사용된 주요 문법을 이해하고 문장에 적용할 수 있다.
""", unsafe_allow_html=True)

# Instruction 페이지 이동
if st.button("📖 학습 안내 보기", use_container_width=True):
    st.switch_page("app_pages/instruction.py")


p = get_progress()

progress = st.session_state.progress

completed = set(
    progress.get("completed_quizzes", [])
)

scenes = set(
    progress.get("scenes", [])
)

completion = round(
    (len(completed) + len(scenes)) / 11 * 100
)

scores = [
    progress[mode]
    for mode in [
        "meaning",
        "spelling",
        "reading",
        "third",
        "imperative"
    ]
    if mode in completed
]

achievement = (
    round(sum(scores) / len(scores))
    if scores else None
)

st.subheader("🚀 My Learning Progress")

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "전체 학습 완료율",
        f"{completion}%"
    )

    st.progress(completion / 100)

with col2:

    st.metric(
        "퀴즈 학습 성취도",
        f"{achievement}%"
        if achievement is not None
        else "미응시"
    )

    st.progress((achievement or 0) / 100)

st.caption(
    "완료율은 퀴즈 5개와 Reading 장면 6개를 기준으로 계산합니다. "
    "성취도는 응시한 퀴즈의 최고 정답률 평균입니다."
)


# 학습 영역 카드 및 페이지 이동
cols = st.columns(3)

pages = [
    (cols[0], "Vocabulary", "🗂️", p["vocabulary"],
     "14개의 핵심 어휘를 학습해요.",
     "app_pages/vocabulary.py"),
    (cols[1], "Reading", "🌍", p["reading"],
     "6개의 장면으로 인사 문화를 배워요.",
     "app_pages/reading.py"),
    (cols[2], "Grammar", "✏️", p["grammar"],
     "문법 규칙을 배우고 문장에 적용해요.",
     "app_pages/grammar.py"),
]

for col, name, icon, value, desc, page in pages:
    with col:
        st.markdown(
            f'<div class="card"><div class="big-icon">{icon}</div>'
            f'<h3>{name}</h3><p>{desc}</p><strong>{value}%</strong></div>',
            unsafe_allow_html=True
        )
        progress_bar(value)

        if st.button(f"{name} 학습하기 →", key=f"go_{name}",
                     use_container_width=True):
            st.switch_page(page)

st.subheader("🗺️ Our Destinations")

cols = st.columns(5)

for col, item in zip(cols, [
    "🇰🇷 Korea\n\n**Bow**",
    "🇺🇸 The USA\n\n**Shake hands**",
    "🇫🇷 France\n\n**La bise**",
    "🇳🇿 New Zealand\n\n**Hongi**",
    "🇹🇭 Thailand\n\n**Wai**"
]):
    with col:
        st.markdown(
            f'<div class="example">{item.replace(chr(10), "<br>")}</div>',
            unsafe_allow_html=True
        )

st.caption(
    "인사법은 지역, 상황, 사람에 따라 달라질 수 있어요. "
    "신체 접촉이 포함된 인사법은 상대방의 의사를 존중해야 해요."
)

# Guestbook 바로가기
st.markdown("---")
if st.button("💌 방명록 바로가기", use_container_width=True):
    st.switch_page("app_pages/guestbook.py")
