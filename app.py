import streamlit as st
from pathlib import Path
from app_pages.common import init_state, inject_css

st.set_page_config(
    page_title="Hello Around the World",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_state()
inject_css()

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
