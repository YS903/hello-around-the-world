
import streamlit as st
from app_pages.common import init_state, inject_css
from db_supabase import login_student, login_teacher, register_student

st.set_page_config(
    page_title="Hello Around the World",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_state()
inject_css()


def render_login_screen():
    st.title("🌍 Hello Around the World")
    st.caption("로그인 방법을 선택해 주세요.")

    student_tab, teacher_tab = st.tabs(["학생 로그인", "교사 로그인"])

    # Student login and registration
    with student_tab:
        login_tab, signup_tab = st.tabs(["로그인", "최초 계정 등록"])

        with login_tab:
            with st.form("student_login_form"):
                student_id = st.text_input(
                    "학번",
                    placeholder="예: 20260101"
                )
                password = st.text_input(
                    "비밀번호",
                    type="password"
                )
                submitted = st.form_submit_button(
                    "학생 로그인",
                    type="primary"
                )

            if submitted:
                ok, student_info, msg = login_student(
                    student_id,
                    password
                )

                if ok and student_info:
                    st.session_state["student"] = student_info
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        with signup_tab:
            with st.form("student_signup_form"):
                new_id = st.text_input(
                    "학번",
                    key="reg_id",
                    placeholder="예: 20260101"
                )
                new_name = st.text_input(
                    "이름",
                    key="reg_name",
                    placeholder="예: 홍길동"
                )
                new_pw = st.text_input(
                    "비밀번호 설정",
                    type="password",
                    key="reg_pw"
                )
                reg_submitted = st.form_submit_button("계정 만들기")

            if reg_submitted:
                ok, msg = register_student(
                    new_id,
                    new_name,
                    new_pw
                )

                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

    # Teacher login
    with teacher_tab:
        with st.form("teacher_login_form"):
            email = st.text_input(
                "교사 이메일",
                placeholder="teacher@gmail.com"
            )
            teacher_password = st.text_input(
                "비밀번호",
                type="password"
            )
            teacher_submitted = st.form_submit_button(
                "교사 로그인",
                type="primary"
            )

        if teacher_submitted:
            ok, teacher_info, msg = login_teacher(
                email,
                teacher_password
            )

            if ok and teacher_info:
                st.session_state["student"] = {
                    "name": teacher_info["name"],
                    "student_id": "Teacher",
                    "role": "teacher"
                }
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


# Login screen
if "student" not in st.session_state or not st.session_state["student"]:
    render_login_screen()
    st.stop()


# Sidebar
with st.sidebar:
    user = st.session_state["student"]

    if user.get("role") == "teacher":
        st.write(f"**{user['name']}** (Teacher)")
    else:
        st.write(f"**{user['name']}** ({user['student_id']})")

    if st.button("로그아웃"):
        del st.session_state["student"]
        st.rerun()


# Navigation
home = st.Page(
    "app_pages/home.py",
    title="Home",
    icon="🏠",
    default=True
)
instruction = st.Page(
    "app_pages/instruction.py",
    title="Instruction",
    icon="📖"
)
vocabulary = st.Page(
    "app_pages/vocabulary.py",
    title="Vocabulary",
    icon="🗂️"
)
reading = st.Page(
    "app_pages/reading.py",
    title="Reading",
    icon="🌍"
)
grammar = st.Page(
    "app_pages/grammar.py",
    title="Grammar",
    icon="✏️"
)
guestbook = st.Page(
    "app_pages/guestbook.py",
    title="Guestbook",
    icon="💌"
)
account = st.Page(
    "app_pages/account.py",
    title="Account",
    icon="👤"
)

pages = st.navigation(
    [
        home,
        instruction,
        vocabulary,
        reading,
        grammar,
        guestbook,
        account
    ],
    position="top"
)

pages.run()
