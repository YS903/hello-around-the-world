
import csv
import io
import json
import time
from datetime import datetime, timezone, timedelta

import streamlit as st

from db_supabase import (
    verify_teacher_pin,
    fetch_all_students,
    fetch_student_logs,
    fetch_all_progress,
    fetch_guestbook
)


# --------------------------------
# Teacher Authentication
# --------------------------------

st.title("📊 Teacher Dashboard")
st.caption("학생 학습 현황 및 성취도 관리")

now = time.time()

if st.session_state.get("teacher_authenticated"):

    authenticated_at = st.session_state.get(
        "teacher_authenticated_at", 0
    )

    # 인증 유효 시간: 30분
    if now - authenticated_at > 1800:
        st.session_state["teacher_authenticated"] = False


if not st.session_state.get("teacher_authenticated"):

    locked_until = st.session_state.get(
        "teacher_pin_locked_until", 0
    )

    if now < locked_until:

        st.error(
            "인증 시도 횟수를 초과했습니다. "
            "5분 후 다시 시도해 주세요."
        )

        st.stop()

    if locked_until:

        st.session_state["teacher_pin_failures"] = 0
        st.session_state["teacher_pin_locked_until"] = 0

    with st.form("teacher_pin_form"):

        pin = st.text_input(
            "교사용 PIN",
            type="password"
        )

        submitted = st.form_submit_button(
            "교사 인증",
            type="primary"
        )

    if submitted:

        if verify_teacher_pin(pin):

            st.session_state["teacher_authenticated"] = True
            st.session_state["teacher_authenticated_at"] = now
            st.session_state["teacher_pin_failures"] = 0

            st.rerun()

        else:

            failures = (
                st.session_state.get(
                    "teacher_pin_failures", 0
                ) + 1
            )

            st.session_state["teacher_pin_failures"] = failures

            if failures >= 5:

                st.session_state[
                    "teacher_pin_locked_until"
                ] = now + 300

                st.rerun()

            st.error(
                f"PIN이 일치하지 않습니다. "
                f"남은 시도: {5 - failures}회"
            )

    st.stop()


# --------------------------------
# Teacher Logout
# --------------------------------

left, right = st.columns([4, 1])

with left:
    st.success("교사 인증 완료")

with right:

    if st.button("교사 인증 해제"):

        st.session_state.pop(
            "teacher_authenticated", None
        )

        st.session_state.pop(
            "teacher_authenticated_at", None
        )

        st.rerun()


# --------------------------------
# Constants
# --------------------------------

QUIZ_NAMES = {
    "meaning": "Meaning Test",
    "spelling": "Spelling Test",
    "reading": "Reading Quiz",
    "third": "3인칭 단수 Quiz",
    "imperative": "명령문 Quiz"
}

SCENE_NAMES = [
    "캠프 첫날",
    "미국: 악수",
    "프랑스: 볼 인사",
    "뉴질랜드: 홍이",
    "태국: 와이",
    "캠프파이어"
]


# --------------------------------
# Helper Functions
# --------------------------------

def safe_percent(value):

    try:
        return max(0, min(100, round(float(value))))
    except (TypeError, ValueError, OverflowError):
        return 0


def average(values):

    if not values:
        return None

    return round(sum(values) / len(values), 1)


def percent_text(value):

    return "-" if value is None else f"{value}%"


def format_time(value):

    if not value:
        return "-"

    try:
        dt = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

        kst = timezone(timedelta(hours=9))

        return dt.astimezone(kst).strftime(
            "%Y-%m-%d %H:%M"
        )

    except Exception:
        return str(value)


def get_details(log):

    details = log.get("details") or {}

    if isinstance(details, dict):
        return details

    return {}


def quiz_accuracy(log):

    try:
        score = float(log.get("score") or 0)
        maximum = float(log.get("max_score") or 0)

        if maximum > 0:
            return safe_percent(
                score / maximum * 100
            )

    except (TypeError, ValueError):
        pass

    return None


def csv_safe(value):

    if isinstance(value, (dict, list)):
        value = json.dumps(
            value, ensure_ascii=False
        )

    # Excel 수식 삽입 방지
    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):

            return "'" + value

    return value


def make_csv(rows):

    if not rows:
        return b""

    buffer = io.StringIO()

    writer = csv.DictWriter(
        buffer,
        fieldnames=list(rows[0].keys())
    )

    writer.writeheader()

    for row in rows:

        writer.writerow({
            key: csv_safe(value)
            for key, value in row.items()
        })

    return buffer.getvalue().encode("utf-8-sig")


def download_csv(label, rows, filename, key):

    if rows:

        st.download_button(
            label=label,
            data=make_csv(rows),
            file_name=filename,
            mime="text/csv",
            key=key,
            use_container_width=True
        )


# --------------------------------
# Load Data
# --------------------------------
import logging

try:
    stage = "profiles"
    students = fetch_all_students()

    stage = "learning_records"
    logs = fetch_student_logs()

    stage = "user_progress"
    progress_rows = fetch_all_progress()

    stage = "guestbook"
    guests = fetch_guestbook()

except Exception as e:
    logging.exception("Dashboard data loading failed")

    st.error(f"데이터 조회 실패: {stage}")
    st.error(f"오류 유형: {type(e).__name__}")
    st.error(f"오류 코드: {getattr(e, 'code', 'Unknown')}")

    st.stop()
   


student_map = {
    str(s["user_id"]): s
    for s in students
}

progress_map = {
    str(row["user_id"]): row.get("progress") or {}
    for row in progress_rows
}

logs = [
    log for log in logs
    if str(log.get("user_id")) in student_map
]

guests = [
    guest for guest in guests
    if str(guest.get("user_id")) in student_map
]

quiz_logs = [
    log for log in logs
    if log.get("event_type") == "quiz"
]


# --------------------------------
# Student Report
# --------------------------------

def build_report(student):

    uid = str(student["user_id"])

    progress = progress_map.get(uid, {})

    student_logs = [
        log for log in logs
        if str(log.get("user_id")) == uid
    ]

    regular_quizzes = [
        log for log in student_logs
        if log.get("event_type") == "quiz"
        and not get_details(log).get("review", False)
    ]

    completed = set(
        progress.get("completed_quizzes", []) or []
    )

    scenes = {
        index
        for index in progress.get("scenes", [])
        if isinstance(index, int)
        and 0 <= index < 6
    }

    # 기존 데이터 호환
    for mode in QUIZ_NAMES:

        if safe_percent(progress.get(mode, 0)) > 0:
            completed.add(mode)

    # 학습 기록을 통해 완료 여부 보완
    for log in student_logs:

        details = get_details(log)

        if (
            log.get("event_type") == "quiz"
            and not details.get("review", False)
        ):

            mode = details.get("mode")

            if mode in QUIZ_NAMES:
                completed.add(mode)

        if log.get("event_type") == "completion":

            index = details.get("scene_index")

            if isinstance(index, int) and 0 <= index < 6:
                scenes.add(index)

    completed = completed.intersection(QUIZ_NAMES)

    # 퀴즈별 최고 정답률
    scores = {}

    for mode in QUIZ_NAMES:

        mode_logs = [
            log for log in regular_quizzes
            if get_details(log).get("mode") == mode
        ]

        values = [
            quiz_accuracy(log)
            for log in mode_logs
            if quiz_accuracy(log) is not None
        ]

        if mode in completed:

            values.append(
                safe_percent(progress.get(mode, 0))
            )

        scores[mode] = max(values) if values else None

    # 5개 퀴즈 + 6개 Reading 장면
    completion_rate = round(
        (len(completed) + len(scenes)) / 11 * 100
    )

    achievement = average([
        value for value in scores.values()
        if value is not None
    ])

    first_accuracies = [
        safe_percent(
            get_details(log)["first_accuracy"]
        )
        for log in regular_quizzes
        if get_details(log).get("first_accuracy") is not None
    ]

    timestamps = [
        log["created_at"]
        for log in student_logs
        if log.get("created_at")
    ]

    latest = max(timestamps) if timestamps else None

    guest_count = sum(
        str(guest.get("user_id")) == uid
        for guest in guests
    )

    return {
        "user_id": uid,
        "student_code": student.get("student_code", ""),
        "name": student.get("display_name", ""),
        "completion": completion_rate,
        "achievement": achievement,
        "first_accuracy": average(first_accuracies),
        "completed": completed,
        "scenes": scenes,
        "scores": scores,
        "quiz_count": len(regular_quizzes),
        "latest": latest,
        "guest_count": guest_count
    }


reports = [
    build_report(student)
    for student in students
]


def report_row(report):

    row = {
        "학번": report["student_code"],
        "이름": report["name"],
        "학습 완료율(%)": report["completion"],
        "성취도(%)": report["achievement"],
        "첫 시도 평균 정답률(%)": report["first_accuracy"]
    }

    for mode, name in QUIZ_NAMES.items():

        row[name + " 최고 정답률(%)"] = (
            report["scores"][mode]
        )

        row[name + " 완료 여부"] = (
            "완료"
            if mode in report["completed"]
            else "미완료"
        )

    for index, name in enumerate(SCENE_NAMES):

        row[f"Scene {index + 1} {name}"] = (
            "완료"
            if index in report["scenes"]
            else "미완료"
        )

    row["Reading 완료 장면"] = (
        f'{len(report["scenes"])}/6'
    )

    row["퀴즈 응시 횟수"] = report["quiz_count"]
    row["방명록 작성 수"] = report["guest_count"]
    row["최근 학습 시간"] = format_time(report["latest"])

    return row


def log_row(log):

    student = student_map.get(
        str(log.get("user_id")), {}
    )

    details = get_details(log)

    return {
        "학번": student.get("student_code", ""),
        "이름": student.get("display_name", ""),
        "활동명": log.get("activity_name", ""),
        "활동 유형": log.get("event_type", ""),
        "점수": log.get("score"),
        "만점": log.get("max_score"),
        "정답률(%)": quiz_accuracy(log),
        "첫 시도 정답률(%)": details.get("first_accuracy"),
        "오답 수": details.get("wrong_count"),
        "복습 여부": (
            "복습" if details.get("review") else "일반"
        ),
        "기록 시간": format_time(log.get("created_at")),
        "세부 내용": json.dumps(
            details, ensure_ascii=False
        )
    }


# --------------------------------
# Dashboard Summary
# --------------------------------

mean_completion = average([
    r["completion"] for r in reports
])

mean_achievement = average([
    r["achievement"] for r in reports
    if r["achievement"] is not None
])

cols = st.columns(4)

cols[0].metric(
    "등록 학생 수",
    f"{len(students)}명"
)

cols[1].metric(
    "평균 학습 완료율",
    percent_text(mean_completion)
)

cols[2].metric(
    "평균 학습 성취도",
    percent_text(mean_achievement)
)

cols[3].metric(
    "전체 퀴즈 기록",
    f"{len(quiz_logs)}건"
)

st.caption(
    "완료율: 5개 퀴즈와 6개 Reading 장면의 완료 비율 / "
    "성취도: 응시한 정규 퀴즈의 영역별 최고 정답률 평균"
)

st.divider()


# --------------------------------
# Dashboard Tabs
# --------------------------------

overview, individual, activities, quizzes, guest_tab = st.tabs([
    "📈 전체 학습 현황",
    "👤 학생별 리포트",
    "📚 활동 기록",
    "📝 퀴즈 결과",
    "💌 방명록"
])


# --------------------------------
# 1. Overview
# --------------------------------

with overview:

    st.subheader("전체 학생 학습 현황")

    search = st.text_input(
        "학생 검색",
        placeholder="학번 또는 이름 입력"
    ).strip().lower()

    filtered_reports = [
        r for r in reports
        if search in str(r["student_code"]).lower()
        or search in str(r["name"]).lower()
    ]

    rows = [
        report_row(r)
        for r in filtered_reports
    ]

    if rows:

        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True,
            column_config={
                "학습 완료율(%)": st.column_config.ProgressColumn(
                    min_value=0,
                    max_value=100,
                    format="%d%%"
                ),
                "성취도(%)": st.column_config.ProgressColumn(
                    min_value=0,
                    max_value=100,
                    format="%.1f%%"
                )
            }
        )

        download_csv(
            "📥 학생 학습 리포트 CSV 다운로드",
            rows,
            "student_learning_report.csv",
            "download_overview"
        )

    else:
        st.info("조회할 학생이 없습니다.")

    st.subheader("퀴즈별 평균 성취도")

    for mode, name in QUIZ_NAMES.items():

        values = [
            r["scores"][mode]
            for r in reports
            if r["scores"][mode] is not None
        ]

        value = average(values)

        st.write(
            f"**{name}** · {percent_text(value)} "
            f"({len(values)}명 응시)"
        )

        st.progress((value or 0) / 100)


# --------------------------------
# 2. Individual Student Report
# --------------------------------

with individual:

    st.subheader("학생별 상세 리포트")

    if not reports:

        st.info("등록된 학생이 없습니다.")

    else:

        options = {
            r["user_id"]: r
            for r in reports
        }

        selected_id = st.selectbox(
            "학생 선택",
            options=list(options),
            format_func=lambda uid: (
                f'{options[uid]["name"]} '
                f'({options[uid]["student_code"]})'
            )
        )

        report = options[selected_id]

        st.write(f'**학생 이름:** {report["name"]}')
        st.write(f'**학번:** {report["student_code"]}')

        cols = st.columns(3)

        cols[0].metric(
            "학습 완료율",
            percent_text(report["completion"])
        )

        cols[1].metric(
            "학습 성취도",
            percent_text(report["achievement"])
        )

        cols[2].metric(
            "퀴즈 응시 횟수",
            report["quiz_count"]
        )

        st.caption(
            "최근 학습: " +
            format_time(report["latest"])
        )

        st.subheader("🗂️ Vocabulary")

        for mode in ["meaning", "spelling"]:

            score = report["scores"][mode]

            status = (
                "완료" if mode in report["completed"]
                else "미응시"
            )

            st.write(
                f"**{QUIZ_NAMES[mode]}** · "
                f"{status} · {percent_text(score)}"
            )

            st.progress((score or 0) / 100)

        st.subheader("🌍 Reading")

        for index, name in enumerate(SCENE_NAMES):

            completed = index in report["scenes"]

            st.write(
                f'{"✅" if completed else "⬜"} '
                f'Scene {index + 1} · {name}'
            )

        st.caption(
            f'{len(report["scenes"])}/6 장면 완료'
        )

        st.progress(
            len(report["scenes"]) / 6
        )

        st.write(
            "**Reading Quiz** · " +
            percent_text(report["scores"]["reading"])
        )

        st.progress(
            (report["scores"]["reading"] or 0) / 100
        )

        st.subheader("✏️ Grammar")

        for mode in ["third", "imperative"]:

            score = report["scores"][mode]

            st.write(
                f"**{QUIZ_NAMES[mode]}** · "
                f"{percent_text(score)}"
            )

            st.progress((score or 0) / 100)

        st.subheader("📝 학생 퀴즈 응시 기록")

        selected_logs = [
            log for log in logs
            if str(log.get("user_id")) == selected_id
        ]

        selected_quizzes = [
            log_row(log)
            for log in selected_logs
            if log.get("event_type") == "quiz"
        ]

        if selected_quizzes:

            st.dataframe(
                selected_quizzes,
                hide_index=True,
                use_container_width=True
            )

        else:
            st.info("퀴즈 기록이 없습니다.")

        st.subheader("💌 학습 소감")

        selected_guests = [
            guest for guest in guests
            if str(guest.get("user_id")) == selected_id
        ]

        if selected_guests:

            for guest in selected_guests:

                with st.container(border=True):

                    st.write(guest.get("country", ""))
                    st.write(guest.get("message", ""))
                    st.caption(
                        format_time(guest.get("created_at"))
                    )

        else:
            st.info("작성한 방명록이 없습니다.")

        st.divider()

        download_csv(
            "📥 이 학생의 성취도 리포트 다운로드",
            [report_row(report)],
            f'{report["student_code"]}_report.csv',
            "download_individual"
        )

        download_csv(
            "📥 이 학생의 전체 활동 기록 다운로드",
            [log_row(log) for log in selected_logs],
            f'{report["student_code"]}_activities.csv',
            "download_individual_logs"
        )


# --------------------------------
# 3. Activity Records
# --------------------------------

with activities:

    st.subheader("전체 학습 활동 기록")

    activity_filter = st.selectbox(
        "활동 유형",
        ["전체", "quiz", "completion", "activity"]
    )

    selected_logs = [
        log for log in logs
        if activity_filter == "전체"
        or log.get("event_type") == activity_filter
    ]

    rows = [
        log_row(log)
        for log in selected_logs
    ]

    if rows:

        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True
        )

        download_csv(
            "📥 전체 학습 활동 CSV 다운로드",
            rows,
            "student_activity_records.csv",
            "download_activities"
        )

    else:
        st.info("학습 활동 기록이 없습니다.")


# --------------------------------
# 4. Quiz Records
# --------------------------------

with quizzes:

    st.subheader("퀴즈 응시 결과")

    include_review = st.checkbox(
        "오답 복습 기록 포함",
        value=True
    )

    selected_quizzes = [
        log for log in quiz_logs
        if include_review
        or not get_details(log).get("review", False)
    ]

    rows = [
        log_row(log)
        for log in selected_quizzes
    ]

    if rows:

        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True
        )

        download_csv(
            "📥 퀴즈 결과 CSV 다운로드",
            rows,
            "student_quiz_results.csv",
            "download_quizzes"
        )

    else:
        st.info("퀴즈 응시 기록이 없습니다.")


# --------------------------------
# 5. Guestbook Records
# --------------------------------

with guest_tab:

    st.subheader("학생 방명록")

    rows = []

    for guest in guests:

        student = student_map.get(
            str(guest.get("user_id")), {}
        )

        rows.append({
            "학번": student.get("student_code", ""),
            "학생 이름": student.get("display_name", ""),
            "별명": guest.get("name", ""),
            "인사 문화": guest.get("country", ""),
            "학습 소감": guest.get("message", ""),
            "작성 시간": format_time(
                guest.get("created_at")
            )
        })

    if rows:

        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True
        )

        download_csv(
            "📥 방명록 CSV 다운로드",
            rows,
            "student_guestbook.csv",
            "download_guestbook"
        )

    else:
        st.info("작성된 방명록이 없습니다.")


# --------------------------------
# Refresh
# --------------------------------

st.divider()

if st.button("🔄 대시보드 새로고침"):
    st.rerun()
