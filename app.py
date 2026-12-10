
import streamlit as st

from app_pages.common import (
    init_state,
    inject_css,
    load_cloud_data
)

from db_supabase import (
    login_student,
    register_student
)


st.set_page_config(
    page_title="Hello Around the World",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

init_state()
inject_css()


# --------------------------------
# Student Login Screen
# --------------------------------

def render_login_screen():

    st.title("🌍 Hello Around the World")
    st.caption("학번으로 로그인하고 영어 학습을 시작하세요.")

    login_tab, signup_tab = st.tabs([
        "학생 로그인",
        "최초 계정 등록"
    ])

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
                st.session_state.pop("quiz", None)
                st.session_state.pop("teacher_authenticated", None)

                load_cloud_data()

                st.rerun()

            else:
                st.error(msg)

    with signup_tab:

        with st.form("student_signup_form"):

            new_id = st.text_input(
                "학번",
                placeholder="예: 20260101"
            )

            new_name = st.text_input(
                "이름",
                placeholder="예: 홍길동"
            )

            new_pw = st.text_input(
                "비밀번호 설정",
                type="password"
            )

            confirm_pw = st.text_input(
                "비밀번호 확인",
                type="password"
            )

            submitted = st.form_submit_button(
                "계정 만들기"
            )

        if submitted:

            if new_pw != confirm_pw:
                st.error("비밀번호가 일치하지 않습니다.")

            else:
                ok, msg = register_student(
                    new_id,
                    new_name,
                    new_pw
                )

                if ok:
                    st.success(msg)
                else:
                    st.error(msg)


# --------------------------------
# Logout
# --------------------------------

def logout():

    client = st.session_state.get("supabase")

    if client:
        try:
            client.auth.sign_out()
        except Exception:
            pass

    for key in list(st.session_state.keys()):
        if key not in ("teacher_pin_failures", "teacher_pin_locked_until"):
            del st.session_state[key]

    st.rerun()


# --------------------------------
# Teacher Page
# --------------------------------

teacher = st.Page(
    "app_pages/teacher.py",
    title="Teacher Dashboard",
    icon="📊",
    url_path="teacher"
)


# --------------------------------
# Navigation Before Login
# --------------------------------

if not st.session_state.get("student"):

    login = st.Page(
        render_login_screen,
        title="Student Login",
        icon="🔐",
        default=True
    )

    pages = st.navigation(
        [login, teacher],
        position="top"
    )

    pages.run()
    st.stop()


# --------------------------------
# Sidebar
# --------------------------------

with st.sidebar:

    student = st.session_state["student"]

    st.write(f'**{student["name"]}**')
    st.caption(f'학번: {student["student_id"]}')

    if st.button("로그아웃"):
        logout()


# --------------------------------
# Student Navigation
# --------------------------------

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
        account,
        teacher
    ],
    position="top"
)

pages.run()

