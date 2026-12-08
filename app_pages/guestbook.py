import streamlit as st
from datetime import datetime
from app_pages.common import set_page_title

set_page_title("💌 Guestbook", "오늘 배운 인사 문화와 영어 표현을 기록해 보세요!")

st.markdown("""
<div class="card">
<h3>✈️ My Travel Diary</h3>
<div class="example"><b>Sentence Starters</b><br>
My favorite greeting is _____.<br>
I learned about _____.<br>
In _____, people _____.<br>
Let’s respect different cultures!
</div></div>
""", unsafe_allow_html=True)

with st.form("guestbook_form", clear_on_submit=True):
    name = st.text_input("별명", max_chars=20, placeholder="영어 별명 또는 닉네임")
    country = st.selectbox("가장 인상 깊었던 인사 문화", [
        "🇰🇷 Korea - Bow", "🇺🇸 The USA - Shake hands",
        "🇫🇷 France - La bise", "🇳🇿 New Zealand - Hongi",
        "🇹🇭 Thailand - Wai"
    ])
    message = st.text_area("오늘의 학습 소감", max_chars=300, placeholder="I like the wai. It shows respect.")
    st.caption("영어로 한 문장 이상 작성해 보세요. 실명, 연락처 등 개인정보는 입력하지 마세요.")
    submitted = st.form_submit_button("💌 Leave a Message", type="primary")

if submitted:
    if not name.strip() or not message.strip():
        st.error("별명과 학습 소감을 입력해 주세요.")
    else:
        entry = {
            "name": name.strip(), "country": country, "message": message.strip(),
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        client = st.session_state.get("supabase")
        user = st.session_state.get("user")
        if client and user:
            try:
                client.table("guestbook").insert({
                    "user_id": user.id, **entry
                }).execute()
                st.success("방명록을 저장했어요.")
            except Exception as exc:
                st.error(f"저장에 실패했어요: {exc}")
        else:
            st.session_state.guests.insert(0, entry)
            st.success("현재 실행 중인 세션에 기록했어요. 계정으로 로그인하면 데이터베이스에 저장할 수 있어요.")
        st.rerun()

st.subheader("📮 Travel Messages")
client = st.session_state.get("supabase")
user = st.session_state.get("user")
entries = []
if client and user:
    try:
        result = client.table("guestbook").select("*").order("created_at", desc=True).execute()
        entries = result.data or []
    except Exception:
        entries = st.session_state.guests
else:
    entries = st.session_state.guests

if not entries:
    st.info("첫 번째 여행 기록을 남겨 보세요!")
else:
    for entry in entries:
        with st.container(border=True):
            st.markdown(f'**🌟 {entry.get("name", "Guest")}** · {entry.get("date", str(entry.get("created_at", ""))[:10])}')
            st.caption(entry.get("country", ""))
            st.write(entry.get("message", ""))
            if client and user and entry.get("user_id") == user.id:
                if st.button("내 기록 삭제", key=f'del_{entry["id"]}'):
                    client.table("guestbook").delete().eq("id", entry["id"]).eq("user_id", user.id).execute()
                    st.rerun()
