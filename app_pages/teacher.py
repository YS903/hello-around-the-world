import pandas as pd
import streamlit as st
from db_supabase import fetch_all_students, fetch_student_logs

st.set_page_config(
    page_title="교사용 대시보드 | Hello Around the World",
    page_icon="📊",
    layout="wide",
)


def render_teacher_login() -> None:
    st.title("🔐 교사용 관리자 로그인")
    st.caption("교사용 비밀번호를 입력하면 학생 계정과 학습·퀴즈 기록을 조회할 수 있습니다.")

    configured_pw = st.secrets.get("teacher_password", "")
    if not configured_pw:
        st.warning("`.streamlit/secrets.toml`에 `teacher_password`가 설정되어 있지 않습니다.")

    with st.form("teacher_login_form"):
        entered_pw = st.text_input("교사용 비밀번호", type="password")
        submitted = st.form_submit_button("접속하기", type="primary")

    if submitted:
        if configured_pw and entered_pw == configured_pw:
            st.session_state["teacher_authenticated"] = True
            st.rerun()
        else:
            st.error("비밀번호가 올바르지 않습니다.")


if not st.session_state.get("teacher_authenticated"):
    render_teacher_login()
    st.stop()

with st.sidebar:
    st.success("교사용 모드 접속 중")
    if st.button("새로고침"):
        st.rerun()
    if st.button("로그아웃"):
        st.session_state["teacher_authenticated"] = False
        st.rerun()

st.title("📊 교사용 학생 활동 및 퀴즈 기록")

students = fetch_all_students()
logs = fetch_student_logs()

students_df = pd.DataFrame(students) if students else pd.DataFrame(columns=["student_id", "name", "created_at"])
logs_df = pd.DataFrame(logs) if logs else pd.DataFrame(columns=["id", "student_id", "activity_type", "detail", "created_at"])

if not students_df.empty and not logs_df.empty:
    name_map = dict(zip(students_df["student_id"], students_df["name"]))
    logs_df["student_name"] = logs_df["student_id"].map(name_map).fillna("(미등록 학번)")
elif not logs_df.empty:
    logs_df["student_name"] = "(미등록 학번)"

# 상단 요약 지표
quiz_count = 0
if not logs_df.empty and "activity_type" in logs_df.columns:
    quiz_count = int((logs_df["activity_type"] == "quiz").sum())

c1, c2, c3 = st.columns(3)
c1.metric("등록 학생 수", f"{len(students_df)}명")
c2.metric("전체 활동 로그", f"{len(logs_df)}건")
c3.metric("퀴즈 제출 수", f"{quiz_count}건")

st.divider()

# 필터 영역
filter_col1, filter_col2 = st.columns(2)

student_options = ["전체"] + [
    f"{row['student_id']} - {row['name']}" for _, row in students_df.iterrows()
]
with filter_col1:
    selected_student = st.selectbox("학생 필터", student_options)

activity_types = ["전체"]
if not logs_df.empty and "activity_type" in logs_df.columns:
    activity_types += sorted(logs_df["activity_type"].dropna().unique().tolist())

with filter_col2:
    selected_activity = st.selectbox("활동 유형 필터", activity_types)

filtered_logs = logs_df.copy()
if not filtered_logs.empty:
    if selected_student != "전체":
        target_id = selected_student.split(" - ", 1)[0].strip()
        filtered_logs = filtered_logs[filtered_logs["student_id"] == target_id]
    if selected_activity != "전체":
        filtered_logs = filtered_logs[filtered_logs["activity_type"] == selected_activity]

tab_all, tab_quiz, tab_students = st.tabs(["📋 전체 활동 로그", "✍️ 퀴즈 기록 요약", "👩‍🎓 등록 학생 목록"])

with tab_all:
    if filtered_logs.empty:
        st.info("조건에 맞는 활동 기록이 없습니다.")
    else:
        display_cols = [
            col for col in ["created_at", "student_id", "student_name", "activity_type", "detail"]
            if col in filtered_logs.columns
        ]
        st.dataframe(filtered_logs[display_cols], use_container_width=True, hide_index=True)

        csv_bytes = filtered_logs[display_cols].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="CSV 다운로드",
            data=csv_bytes,
            file_name="student_activity_logs.csv",
            mime="text/csv",
        )

with tab_quiz:
    if logs_df.empty or "activity_type" not in logs_df.columns:
        st.info("아직 저장된 퀴즈 기록이 없습니다.")
    else:
        quiz_df = logs_df[logs_df["activity_type"] == "quiz"].copy()
        if selected_student != "전체":
            target_id = selected_student.split(" - ", 1)[0].strip()
            quiz_df = quiz_df[quiz_df["student_id"] == target_id]

        if quiz_df.empty:
            st.info("해당 조건의 퀴즈 기록이 없습니다.")
        else:
            details = quiz_df["detail"].apply(lambda d: d if isinstance(d, dict) else {})
            quiz_df["quiz_mode"] = details.apply(lambda d: d.get("mode", "-"))
            quiz_df["score"] = details.apply(lambda d: d.get("score", "-"))
            quiz_df["total"] = details.apply(lambda d: d.get("total", "-"))

            quiz_cols = [
                col for col in ["created_at", "student_id", "student_name", "quiz_mode", "score", "total", "detail"]
                if col in quiz_df.columns
            ]
            st.dataframe(quiz_df[quiz_cols], use_container_width=True, hide_index=True)

with tab_students:
    if students_df.empty:
        st.info("등록된 학생 계정이 없습니다.")
    else:
        st.dataframe(students_df, use_container_width=True, hide_index=True)