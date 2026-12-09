import streamlit as st
from app_pages.common import init_state, inject_css
from db_supabase import login_student, register_student

st.set_page_config(
    page_title="Hello Around the World",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_state()
inject_css()


def render_login_screen() -> None:
    st.title("🌍 Hello Around the World")
    st.caption("학번과 비밀번호로 로그인해 주세요.")

    login_tab, signup_tab = st.tabs(["학생 로그인", "최초 계정 등록"])

    with login_tab:
        with st.form("student_login_form"):
            student_id = st.text_input("학번", placeholder="예: 20260101")
            password = st.text_input("비밀번호", type="password")
            submitted = st.form_submit_button("로그인", type="primary")

        if submitted:
            ok, student_info, msg = login_student(student_id, password)
            if ok and student_info:
                st.session_state["student"] = student_info
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with signup_tab:
        with st.form("student_signup_form"):
            new_id = st.text_input("학번", key="reg_id", placeholder="예: 20260101")
            new_name = st.text_input("이름", key="reg_name", placeholder="예: 홍길동")
            new_pw = st.text_input("비밀번호 설정", type="password", key="reg_pw")
            reg_submitted = st.form_submit_button("계정 만들기")

        if reg_submitted:
            ok, msg = register_student(new_id, new_name, new_pw)
            if ok:
                st.success(msg)
            else:
                st.error(msg)


if "student" not in st.session_state or not st.session_state["student"]:
    render_login_screen()
    st.stop()

with st.sidebar:
    stu = st.session_state["student"]
    st.write(f"**{stu['name']}** ({stu['student_id']})")
    if st.button("로그아웃"):
        del st.session_state["student"]
        st.rerun()

home = st.Page("app_pages/home.py", title="Home", icon="🏠", default=True)
instruction = st.Page("app_pages/instruction.py", title="Instruction", icon="📖")
vocabulary = st.Page("app_pages/vocabulary.py", title="Vocabulary", icon="🗂️")
reading = st.Page("app_pages/reading.py", title="Reading", icon="🌍")
grammar = st.Page("app_pages/grammar.py", title="Grammar", icon="✏️")
guestbook = st.Page("app_pages/guestbook.py", title="Guestbook", icon="💌")
account = st.Page("app_pages/account.py", title="Account", icon="👤")

pages = st.navigation(
    [home, instruction, vocabulary, reading, grammar, guestbook, account],
    position="top",
)
pages.run()