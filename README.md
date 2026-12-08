# Hello Around the World — Streamlit Multipage

기존 `index.html`의 어휘 14개, 읽기 장면 6개, 독해 문제 10개, 3인칭 단수 문제 10개, 명령문 문제 8개를 옮긴 Streamlit Multipage 프로젝트입니다.

## 1. 실행

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## 2. Supabase 로그인과 저장 기능 연결

1. Supabase에서 프로젝트를 생성합니다.
2. SQL Editor에서 `supabase_setup.sql` 내용을 실행합니다.
3. `.streamlit/secrets.toml.example`을 복사해 같은 폴더에 `secrets.toml`로 저장합니다.
4. Supabase Project URL과 Publishable key(또는 anon key)를 입력합니다.
5. 앱의 Account 페이지에서 회원가입 또는 로그인합니다.

`service_role`/secret key는 절대 사용하지 마세요. 이메일 확인이 켜져 있으면 가입 후 이메일 인증을 해야 로그인할 수 있습니다.

## 3. 페이지 구성

- Home: 학습 목표와 진도
- Instruction: 앱 사용법
- Vocabulary: 단어 목록, 뜻 테스트, 철자 테스트
- Reading: 6개 장면, 문장별 번역/발음, 독해 퀴즈
- Grammar: 문법 설명과 두 종류 퀴즈
- Guestbook: 학습 소감 작성 및 삭제
- Account: Supabase 회원가입/로그인

## 4. 참고 및 현재 구현 범위

- 페이지 이동은 Streamlit `st.navigation` / `st.Page` 기반의 실제 Multipage입니다.
- 진도와 퀴즈 상태는 현재 브라우저 세션의 Streamlit session state에 보관됩니다. 로그인하면 진도는 Supabase `user_progress`에 저장됩니다.
- 로그인하지 않은 방명록은 현재 세션에서만 유지됩니다. 로그인하면 Supabase에 저장됩니다.
- 기존 웹앱의 SVG 장면 일러스트는 이 1차 변환에서 생략했고, 장면별 본문·번역·발음·완료 체크는 유지했습니다.
- 브라우저 음성 합성은 Streamlit iframe의 제약 때문에 각 발음 버튼이 브라우저 Speech Synthesis를 사용하도록 구성했습니다. 브라우저 설정에 따라 사용 가능한 영어 음성이 달라질 수 있습니다.
- Streamlit은 HTML과 동일한 픽셀 단위 UI가 아니므로 디자인은 CSS로 최대한 비슷하게 재구성했습니다.
- 배포 전에 Supabase RLS 정책과 계정 흐름을 테스트하세요.
