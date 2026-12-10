
import streamlit as st

from app_pages.common import (
    set_page_title,
    record_activity
)


set_page_title(
    "💌 Guestbook",
    "오늘 배운 인사 문화와 영어 표현을 기록해 보세요!"
)

client = st.session_state.get("supabase")
user = st.session_state.get("user")

if not client or not user:

    st.warning("학생 로그인이 필요합니다.")
    st.stop()


st.markdown("""
<div class="card">
<h3>✈️ My Travel Diary</h3>
<div class="example">
<b>Sentence Starters</b><br>
My favorite greeting is _____.<br>
I learned about _____.<br>
In _____, people _____.<br>
Let’s respect different cultures!
</div>
</div>
""", unsafe_allow_html=True)


# --------------------------------
# Guestbook Form
# --------------------------------

with st.form(
    "guestbook_form",
    clear_on_submit=True
):

    name = st.text_input(
        "별명",
        max_chars=20,
        placeholder="영어 별명 또는 닉네임"
    )

    country = st.selectbox(
        "가장 인상 깊었던 인사 문화",
        [
            "🇰🇷 Korea - Bow",
            "🇺🇸 The USA - Shake hands",
            "🇫🇷 France - La bise",
            "🇳🇿 New Zealand - Hongi",
            "🇹🇭 Thailand - Wai"
        ]
    )

    message = st.text_area(
        "오늘의 학습 소감",
        max_chars=300,
        placeholder="I like the wai. It shows respect."
    )

    st.caption(
        "영어로 한 문장 이상 작성해 보세요. "
        "실명, 연락처 등 개인정보는 입력하지 마세요."
    )

    submitted = st.form_submit_button(
        "💌 Leave a Message",
        type="primary"
    )


# --------------------------------
# Save Guestbook
# --------------------------------

if submitted:

    if not name.strip() or not message.strip():

        st.error(
            "별명과 학습 소감을 입력해 주세요."
        )

    else:

        try:

            client.table("guestbook").insert({
                "user_id": user.id,
                "name": name.strip(),
                "country": country,
                "message": message.strip()
            }).execute()

            saved = record_activity(
                activity_name="Guestbook",
                event_type="activity",
                details={
                    "country": country,
                    "message_length": len(message.strip())
                }
            )

            if saved:
                st.success("방명록을 저장했어요.")

            else:
                st.warning(
                    "방명록은 저장되었지만 "
                    "활동 기록 저장에 실패했어요."
                )

        except Exception:

            st.error("방명록 저장에 실패했어요.")


# --------------------------------
# Load Guestbook
# --------------------------------

st.subheader("📮 Travel Messages")

try:

    result = (
        client.table("guestbook")
        .select("*")
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )

    entries = result.data or []

except Exception:

    st.error("방명록을 불러오지 못했습니다.")
    entries = []


if not entries:

    st.info("첫 번째 여행 기록을 남겨 보세요!")

else:

    for entry in entries:

        with st.container(border=True):

            date = str(
                entry.get("created_at", "")
            )[:10]

            st.write(
                f'🌟 {entry.get("name", "Guest")} · {date}'
            )

            st.caption(
                entry.get("country", "")
            )

            st.write(
                entry.get("message", "")
            )

            if str(entry.get("user_id")) == str(user.id):

                if st.button(
                    "내 기록 삭제",
                    key=f'del_{entry["id"]}'
                ):

                    try:

                        client.table("guestbook").delete().eq(
                            "id", entry["id"]
                        ).eq(
                            "user_id", user.id
                        ).execute()

                        st.rerun()

                    except Exception:

                        st.error("삭제에 실패했습니다.")
