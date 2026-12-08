import streamlit as st
from app_pages.common import set_page_title, load_cloud_data

set_page_title("👤 Account", "Supabase 계정으로 로그인하면 학습 진도를 저장할 수 있어요.")

def get_client():
    try:
        from supabase import create_client
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception:
        return None

if st.session_state.get("user"):
    user = st.session_state.user
    st.success(f"로그인되어 있어요: {user.email}")
    if st.button("로그아웃"):
        try:
            st.session_state.supabase.auth.sign_out()
        except Exception:
            pass
        for key in ["user", "supabase", "quiz"]:
            st.session_state.pop(key, None)
        st.rerun()
else:
    client = get_client()
    if client is None:
        st.warning("Supabase 설정이 아직 없어요. 아래 설정 방법을 따라 secrets.toml을 입력하면 로그인 기능을 사용할 수 있어요.")
    mode = st.radio("계정 메뉴", ["로그인", "회원가입"], horizontal=True)
    with st.form("auth_form"):
        email = st.text_input("이메일")
        password = st.text_input("비밀번호", type="password")
        submitted = st.form_submit_button(mode, type="primary")
    if submitted:
        if not client:
            st.error("Supabase 연결 정보를 먼저 설정해 주세요.")
        else:
            try:
                if mode == "회원가입":
                    response = client.auth.sign_up({"email": email, "password": password})
                    if response.user and not response.session:
                        st.success("가입 요청이 완료됐어요. 이메일 인증 후 로그인해 주세요.")
                    elif response.user:
                        st.session_state.supabase = client
                        st.session_state.user = response.user
                        load_cloud_data()
                        st.rerun()
                else:
                    response = client.auth.sign_in_with_password({"email": email, "password": password})
                    st.session_state.supabase = client
                    st.session_state.user = response.user
                    load_cloud_data()
                    st.success("로그인 성공!")
                    st.rerun()
            except Exception as exc:
                st.error(f"인증에 실패했어요: {exc}")

st.markdown("---")
st.subheader("Supabase 연결 설정")
st.write("프로젝트 루트의 `.streamlit/secrets.toml` 파일에 아래 항목을 입력하세요.")
st.code(
    'SUPABASE_URL = "https://ethviqrziwlaacrgqhef.supabase.co"\n'
    'SUPABASE_KEY = "sb_publishable_rjst3F30zcOowJO2lgP4_w_FbkPPcxf"',
    language="toml"
)
st.caption("service_role 또는 secret key는 브라우저에 노출하거나 공유하면 안 됩니다.")
