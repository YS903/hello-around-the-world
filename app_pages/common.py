
import json
import hashlib
from pathlib import Path

import streamlit as st
from copy import deepcopy

from db_supabase import (
    save_student_progress,
    load_student_progress,
    save_learning_record
)

ROOT = Path(__file__).resolve().parents[1]

DATA = json.loads(
    (ROOT / "data" / "content.json").read_text(encoding="utf-8")
)

WORDS = DATA["words"]
SCENES = DATA["scenes"]
READING_QUESTIONS = DATA["readingQuestions"]
THIRD_QUESTIONS = DATA["thirdPersonQuestions"]
IMPERATIVE_QUESTIONS = DATA["imperativeQuestions"]


DEFAULT_PROGRESS = {
    "meaning": 0,
    "spelling": 0,
    "reading": 0,
    "third": 0,
    "imperative": 0,
    "scenes": [],
    "completed_quizzes": []
}


# --------------------------------
# CSS 및 초기 설정
# --------------------------------

def inject_css():
    css = (ROOT / "styles" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def init_state():

    if "progress" not in st.session_state:
        st.session_state.progress = deepcopy(
            DEFAULT_PROGRESS
        )

    if "guests" not in st.session_state:
        st.session_state.guests = []

    if "accent" not in st.session_state:
        st.session_state.accent = "en-US"

    if "speed" not in st.session_state:
        st.session_state.speed = 0.9

# --------------------------------
# 학습 진도
# --------------------------------

def progress_percent(value):
    return max(0, min(100, round(float(value or 0))))


def get_progress():
    p = st.session_state.progress

    vocabulary = progress_percent(
        (p["meaning"] + p["spelling"]) / 2
    )

    reading = progress_percent(
        (len(p["scenes"]) / 6 * 100 + p["reading"]) / 2
    )

    grammar = progress_percent(
        (p["third"] + p["imperative"]) / 2
    )

    total = progress_percent(
        (vocabulary + reading + grammar) / 3
    )

    return {
        "vocabulary": vocabulary,
        "reading": reading,
        "grammar": grammar,
        "total": total
    }


def progress_bar(value):
    st.progress(progress_percent(value) / 100)


# --------------------------------
# MP3 음성 재생
# --------------------------------

def audio(text, label="🔊 듣기"):
    text = str(text)

    file_hash = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    audio_path = ROOT / "audio" / f"{file_hash}.mp3"

    if audio_path.exists():
        st.caption(label)

        st.audio(
            audio_path.read_bytes(),
            format="audio/mp3"
        )
    else:
        st.warning(
            f"음성 파일을 찾을 수 없어요: {text}"
        )


# --------------------------------
# Supabase 진도 저장
# --------------------------------


def save_progress():

    try:
        save_student_progress(
            st.session_state.progress
        )
        return True

    except Exception:
        st.warning("학습 진도를 저장하지 못했습니다.")
        return False


def load_cloud_data():

    st.session_state.progress = deepcopy(
        DEFAULT_PROGRESS
    )

    try:
        saved = load_student_progress()

        if isinstance(saved, dict):
            st.session_state.progress.update(saved)

        # 이전에 저장된 진도와 호환
        progress = st.session_state.progress

        for mode in [
            "meaning",
            "spelling",
            "reading",
            "third",
            "imperative"
        ]:

            if progress.get(mode, 0) > 0:

                if mode not in progress["completed_quizzes"]:
                    progress["completed_quizzes"].append(mode)

    except Exception:
        st.error("기존 학습 진도를 불러오지 못했습니다.")
        st.session_state.pop("student", None)
        st.session_state.pop("user", None)
        st.session_state.pop("supabase", None)
        st.stop()


def record_activity(
    activity_name,
    event_type="activity",
    score=None,
    max_score=None,
    details=None
):

    try:
        save_learning_record(
            activity_name=activity_name,
            event_type=event_type,
            score=score,
            max_score=max_score,
            details=details
        )

        return True

    except Exception:
        st.warning("학습 활동 기록을 저장하지 못했습니다.")
        return False



# --------------------------------
# 페이지 제목
# --------------------------------

def set_page_title(title, subtitle=None):
    st.title(title)

    if subtitle:
        st.caption(subtitle)


# --------------------------------
# 퀴즈 문제 생성
# --------------------------------

def quiz_questions(mode):
    if mode == "meaning":
        import random

        result = []

        for word in WORDS:
            distractors = [
                x["meaning"]
                for x in WORDS
                if x["word"] != word["word"]
            ]

            options = random.sample(distractors, 3) + [
                word["meaning"]
            ]

            random.shuffle(options)

            result.append({
                "type": "choice",
                "question": word["word"],
                "audio": word["word"],
                "options": options,
                "answer": word["meaning"],
                "hint": "",
                "explanation": (
                    f'{word["word"]}: {word["meaning"]} '
                    f'— {word["translation"]}'
                )
            })

        random.shuffle(result)
        return result

    if mode == "spelling":
        import random

        result = [{
            "type": "typing",
            "question": "발음을 듣고 영어 단어를 입력하세요.",
            "audio": w["word"],
            "answer": w["word"],
            "hint": f'뜻: {w["meaning"]} / 첫 글자: {w["word"][0]}',
            "explanation": f'{w["word"]}: {w["meaning"]}'
        } for w in WORDS]

        random.shuffle(result)
        return result

    if mode == "reading":
        return READING_QUESTIONS.copy()

    if mode == "third":
        return THIRD_QUESTIONS.copy()

    if mode == "imperative":
        return IMPERATIVE_QUESTIONS.copy()

    return []


# --------------------------------
# 퀴즈 시작
# --------------------------------

def start_quiz(mode, questions=None, review=False):
    import random

    qs = [
        dict(q)
        for q in (
            questions
            if questions is not None
            else quiz_questions(mode)
        )
    ]

    random.shuffle(qs)

    for q in qs:
        if q.get("options"):
            random.shuffle(q["options"])

        if q.get("tokens"):
            random.shuffle(q["tokens"])

    st.session_state.quiz = {
        "mode": mode,
        "questions": qs,
        "index": 0,
        "attempts": 0,
        "score": 0,
        "first_correct": 0,
        "wrong": [],
        "answered": False,
        "review": review,
        "feedback": None,
        "chosen": [],
        "selected_option": None
    }


def normalize(value):
    return " ".join(
        str(value)
        .strip()
        .lower()
        .replace("’", "'")
        .replace("‘", "'")
        .split()
    )


# --------------------------------
# 선택형 버튼 색상
# --------------------------------

def style_answer_button(key, color):
    st.markdown(
        f"""
        <style>
        .st-key-{key} button {{
            background-color: {color} !important;
            color: white !important;
            border: 1px solid {color} !important;
        }}

        .st-key-{key} button:hover {{
            background-color: {color} !important;
            color: white !important;
            border: 1px solid {color} !important;
        }}

        .st-key-{key} button:disabled {{
            opacity: 1 !important;
            color: white !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )


# --------------------------------
# 퀴즈 화면
# --------------------------------

def quiz_ui():
    qz = st.session_state.get("quiz")

    if not qz or qz.get("finished"):
        return False

    q = qz["questions"][qz["index"]]

    names = {
        "meaning": "Meaning Test",
        "spelling": "Spelling Test",
        "reading": "Reading Quiz",
        "third": "Third-Person Singular Quiz",
        "imperative": "Imperatives & Let’s Quiz"
    }

    st.markdown(
        f'### {names[qz["mode"]]} '
        f'{"· Review" if qz["review"] else ""}'
    )

    st.caption(
        f'{qz["index"] + 1} / {len(qz["questions"])}'
    )

    st.progress(
        qz["index"] / max(1, len(qz["questions"]))
    )

    st.markdown(
        f'<div class="question">{q["question"]}</div>',
        unsafe_allow_html=True
    )

    if q.get("audio"):
        audio(q["audio"], "🔊 발음 듣기")

    answer = None

    # 선택형 문제
    if q["type"] == "choice":

        for i, option in enumerate(q["options"]):
            button_key = f'choice_{qz["index"]}_{i}'

            # 정답을 맞혔을 때 정답 버튼 초록색
            if qz["answered"] and normalize(option) == normalize(q["answer"]):
                button_color = "#198754"

            # 두 번째 오답 이후 정답 버튼 초록색,
            # 선택한 오답 버튼 빨간색
            elif (
                qz["answered"]
                and qz.get("selected_option") is not None
                and normalize(option) == normalize(qz["selected_option"])
            ):
                button_color = "#dc3545"

            # 첫 번째 오답을 선택한 버튼 빨간색
            elif (
                qz.get("selected_option") is not None
                and qz["attempts"] == 1
                and normalize(option) == normalize(qz["selected_option"])
            ):
                button_color = "#dc3545"

            else:
                button_color = "#3975dc"

            style_answer_button(button_key, button_color)

            if st.button(
                option,
                key=button_key,
                use_container_width=True,
                disabled=qz["answered"]
            ):
                answer = option

    # 주관식 문제
    elif not qz["answered"] and q["type"] == "typing":

        with st.form(f'answer_form_{qz["index"]}'):
            typed = st.text_input(
                "정답 입력",
                key=f'typed_{qz["index"]}'
            )

            submitted = st.form_submit_button("정답 확인")

        if submitted:
            answer = typed

    # 문장 배열 문제
    elif not qz["answered"] and q["type"] == "order":

        st.caption("단어를 올바른 순서로 배열하세요.")

        tokens = q["tokens"]

        if (
            "order_value" not in st.session_state
            or st.session_state.get("order_q") != qz["index"]
        ):
            st.session_state.order_value = []
            st.session_state.order_q = qz["index"]

        remaining = [
            f"{i}: {t}"
            for i, t in enumerate(tokens)
            if i not in st.session_state.order_value
        ]

        chosen = st.multiselect(
            "단어 선택",
            remaining,
            key=f"order_select_{qz['index']}"
        )

        selected_indices = [
            int(x.split(":", 1)[0])
            for x in chosen
        ]

        if st.button(
            "선택한 단어로 답안 만들기",
            key=f"build_{qz['index']}"
        ):
            st.session_state.order_value = selected_indices
            st.rerun()

        if st.session_state.order_value:
            st.write(
                " ".join(
                    tokens[i]
                    for i in st.session_state.order_value
                )
            )

        if st.button(
            "배열한 문장 확인",
            key=f"check_order_{qz['index']}"
        ):
            answer = " ".join(
                tokens[i]
                for i in st.session_state.order_value
            )

    # --------------------------------
    # 정답 확인 및 피드백 처리
    # --------------------------------

    if answer is not None:
        qz["attempts"] += 1
        qz["selected_option"] = answer

        if normalize(answer) == normalize(q["answer"]):

            qz["score"] += 1

            if qz["attempts"] == 1:
                qz["first_correct"] += 1

            qz["feedback"] = ("good", "Good job!")
            qz["answered"] = True

        elif qz["attempts"] == 1:

            if q not in qz["wrong"]:
                qz["wrong"].append(q)

            qz["feedback"] = ("retry", "Try again!")

        else:

            if q not in qz["wrong"]:
                qz["wrong"].append(q)

            qz["feedback"] = (
                "bad",
                f'정답: {q["answer"]}'
            )

            qz["answered"] = True

        st.rerun()

    # --------------------------------
    # 피드백 표시
    # --------------------------------

    if qz.get("feedback"):
        kind, message = qz["feedback"]

        if kind == "good":
            st.success("Good job!")

        elif kind == "retry":
            st.warning("Try again!")

        elif kind == "bad":
            st.error(message)
            st.write(q["explanation"])

    # --------------------------------
    # 다음 문제
    # --------------------------------

    if qz["answered"]:

        if st.button(
            "다음 문제 →"
            if qz["index"] < len(qz["questions"]) - 1
            else "결과 보기",
            type="primary"
        ):
            qz["index"] += 1
            qz["attempts"] = 0
            qz["answered"] = False
            qz["feedback"] = None
            qz["selected_option"] = None

            if "typed_" in st.session_state:
                pass

            if qz["index"] >= len(qz["questions"]):
                finish_quiz()

            st.rerun()

    if st.button("퀴즈 나가기"):
        st.session_state.quiz = None
        st.rerun()

    return True


# --------------------------------
# 퀴즈 종료
# --------------------------------


def finish_quiz():

    qz = st.session_state.quiz

    if qz.get("finished"):
        return

    total = len(qz["questions"])

    accuracy = (
        round(qz["score"] / total * 100)
        if total else 0
    )

    first_accuracy = (
        round(qz["first_correct"] / total * 100)
        if total else 0
    )

    quiz_names = {
        "meaning": "Meaning Test",
        "spelling": "Spelling Test",
        "reading": "Reading Quiz",
        "third": "Third-Person Singular Quiz",
        "imperative": "Imperatives & Let's Quiz"
    }

    mode = qz["mode"]

    # 정규 퀴즈 완료 여부와 최고 점수 저장
    if not qz["review"]:

        progress = st.session_state.progress

        progress[mode] = max(
            progress.get(mode, 0),
            accuracy
        )

        completed = progress.setdefault(
            "completed_quizzes", []
        )

        if mode not in completed:
            completed.append(mode)

        progress_saved = save_progress()

    else:
        progress_saved = True

    # 퀴즈 기록 저장
    record_saved = record_activity(
        activity_name=quiz_names.get(mode, mode),
        event_type="quiz",
        score=qz["score"],
        max_score=total,
        details={
            "mode": mode,
            "accuracy": accuracy,
            "first_correct": qz["first_correct"],
            "first_accuracy": first_accuracy,
            "wrong_count": len(qz["wrong"]),
            "review": qz["review"],
            "wrong_questions": [
                {
                    "question": item.get("question", ""),
                    "answer": item.get("answer", ""),
                    "audio": item.get("audio", "")
                }
                for item in qz["wrong"]
            ]
        }
    )

    qz["save_failed"] = not (
        progress_saved and record_saved
    )

    qz["finished"] = True


# --------------------------------
# 퀴즈 결과
# --------------------------------


def quiz_results():
    qz = st.session_state.get("quiz")

    if not qz or not qz.get("finished"):
        return

    if qz.get("save_failed"):
        st.warning(
            "일부 학습 기록이 서버에 저장되지 않았습니다. "
            "교사에게 알려 주세요."
        )

    total = len(qz["questions"])

    accuracy = (
        round(qz["score"] / total * 100)
        if total else 0
    )


    st.markdown("---")

    st.markdown(
        f'<div class="card center">'
        f'<div class="big-icon">'
        f'{"🏆" if accuracy == 100 else "🌟"}'
        f'</div>'
        f'<h2>Quiz Complete!</h2>'
        f'<div class="score">{accuracy}%</div>'
        f'<p>최종 정답: {qz["score"]} / {total}</p>'
        f'<p>첫 시도 정답: {qz["first_correct"]} / {total}</p>'
        f'<p>복습할 문제: {len(qz["wrong"])}개</p>'
        f'</div>',
        unsafe_allow_html=True
    )

    if qz["wrong"]:
        with st.expander("📝 My Review Notes", expanded=True):

            for i, item in enumerate(qz["wrong"], 1):
                st.markdown(
                    f'**{i}. {item["question"]}**'
                )

                st.write(
                    f'정답: {item["answer"]}'
                )

                st.caption(item["explanation"])

        if st.button("🔁 오답 다시 풀기", type="primary"):
            start_quiz(
                qz["mode"],
                qz["wrong"],
                review=True
            )

            st.rerun()

    if st.button("전체 다시 풀기"):
        start_quiz(qz["mode"])
        st.rerun()

    if st.button("결과 닫기"):
        st.session_state.quiz = None
        st.rerun()
