import streamlit as st
from app_pages.common import WORDS, set_page_title, audio, start_quiz, quiz_ui, quiz_results

set_page_title("🗂️ Vocabulary", "Learn 14 key words and expressions!")

if st.session_state.get("quiz") and st.session_state.quiz["mode"] in ("meaning", "spelling"):
    quiz_ui()
    quiz_results()
    st.stop()

tab = st.tabs(["📚 Word List", "🎯 Meaning Test", "🎧 Spelling Test"])
with tab[0]:
    st.write(f"총 {len(WORDS)}개 어휘")
    for i, w in enumerate(WORDS, 1):
        with st.container(border=True):
            a, b = st.columns([5, 1])
            with a:
                st.caption(f"Word {i} · {w['pos']}")
                st.markdown(f'<div class="word">{w["word"]}</div>', unsafe_allow_html=True)
                st.write(f"**{w['meaning']}**")
                st.markdown(f'<div class="example">{w["example"]}<br><span class="muted">{w["translation"]}</span></div>', unsafe_allow_html=True)
            with b:
                audio(w["word"])
                audio(w["example"], "🔊 예문")
with tab[1]:
    st.markdown('<div class="card center"><div class="big-icon">🎯</div><h3>Meaning Test</h3><p>영어 단어를 보고 알맞은 한국어 뜻을 선택하세요.</p><p>총 14문제 · 무작위 출제</p></div>', unsafe_allow_html=True)
    if st.button("Start Meaning Quiz", type="primary"):
        start_quiz("meaning")
        st.rerun()
with tab[2]:
    st.markdown('<div class="card center"><div class="big-icon">🎧</div><h3>Spelling Test</h3><p>영어 발음을 듣고 정확한 철자를 입력하세요.</p><p>숙어는 단어 사이에 띄어쓰기를 해 주세요.</p><p>총 14문제 · 무작위 출제</p></div>', unsafe_allow_html=True)
    if st.button("Start Spelling Quiz", type="primary"):
        start_quiz("spelling")
        st.rerun()
