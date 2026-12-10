
import streamlit as st

from app_pages.common import (
    set_page_title,
    get_progress
)


set_page_title(
    "👤 My Account",
    "나의 계정 정보와 학습 현황"
)

student = st.session_state.get("student")

if not student:

    st.warning("로그인이 필요합니다.")
    st.stop()


# --------------------------------
# Account Information
# --------------------------------

with st.container(border=True):

    st.subheader("학생 계정 정보")

    st.write(f'**이름:** {student["name"]}')
    st.write(f'**학번:** {student["student_id"]}')

    st.success("학생 계정으로 로그인되어 있습니다.")


# --------------------------------
# Learning Status
# --------------------------------

st.subheader("📊 My Learning Report")

progress = st.session_state.progress
p = get_progress()

completed = set(
    progress.get("completed_quizzes", [])
)

scenes = set(
    progress.get("scenes", [])
)

completion = round(
    (len(completed) + len(scenes)) / 11 * 100
)

st.metric(
    "전체 학습 완료율",
    f"{completion}%"
)

st.progress(completion / 100)

for label, key in [
    ("Vocabulary", "vocabulary"),
    ("Reading", "reading"),
    ("Grammar", "grammar")
]:

    st.write(f'**{label}** · {p[key]}%')
    st.progress(p[key] / 100)

st.caption(
    "영역별 점수는 기존 최고 정답률과 "
    "Reading 장면 완료 여부를 반영합니다."
)

st.divider()

st.write(
    f"Reading 완료 장면: {len(scenes)}/6"
)

st.write(
    f"완료한 퀴즈: {len(completed)}/5"
)


# --------------------------------
# Logout
# --------------------------------

if st.button(
    "로그아웃",
    type="primary",
    use_container_width=True
):

    client = st.session_state.get("supabase")

    if client:

        try:
            client.auth.sign_out()
        except Exception:
            pass

    for key in list(st.session_state.keys()):
        if key not in (
            "teacher_pin_failures",
            "teacher_pin_locked_until"
        ):
            del st.session_state[key]

    st.rerun()

