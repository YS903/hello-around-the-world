
import hmac
import re
from datetime import datetime, timezone

import streamlit as st
from supabase import create_client


# --------------------------------
# Supabase Connection
# --------------------------------

def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


def get_supabase_admin():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SECRET_KEY"]
    )


def test_supabase_connection():
    try:
        get_supabase_admin().table("profiles").select(
            "user_id"
        ).limit(1).execute()

        return True, "Connection successful."

    except Exception:
        return False, "Supabase 연결에 실패했습니다."


# --------------------------------
# Student Login
# --------------------------------

def login_student(student_code, password):
    try:
        student_code = student_code.strip().lower()

        email = (
            f"{student_code}@students.example.invalid"
        )

        client = get_supabase()

        response = client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        user = response.user

        result = (
            client.table("profiles")
            .select("*")
            .eq("user_id", user.id)
            .execute()
        )

        if not result.data:
            return False, None, "학생 계정이 없습니다."

        profile = result.data[0]

        if profile.get("role") != "student":
            return False, None, "학생 계정이 아닙니다."

        st.session_state["supabase"] = client
        st.session_state["user"] = user

        student_info = {
            "user_id": user.id,
            "student_id": profile["student_code"],
            "name": profile["display_name"],
            "role": "student"
        }

        return True, student_info, "로그인 성공!"

    except Exception:
        return False, None, "학번 또는 비밀번호를 확인해 주세요."


# --------------------------------
# Student Registration
# --------------------------------

def register_student(student_code, display_name, password):
    student_code = student_code.strip().lower()
    display_name = display_name.strip()

    if not student_code or not display_name:
        return False, "학번과 이름을 입력해 주세요."

    if not re.fullmatch(r"[a-z0-9_-]{1,40}", student_code):
        return False, "학번은 영문, 숫자, _, -만 사용할 수 있습니다."

    if len(password) < 8:
        return False, "비밀번호는 8자 이상이어야 합니다."

    admin = get_supabase_admin()
    created_user = None

    try:
        existing = (
            admin.table("profiles")
            .select("student_code")
            .eq("student_code", student_code)
            .execute()
        )

        if existing.data:
            return False, "이미 등록된 학번입니다."

        email = f"{student_code}@students.example.invalid"

        response = admin.auth.admin.create_user({
            "email": email,
            "password": password,
            "email_confirm": True
        })

        created_user = response.user

        if not created_user:
            return False, "계정 생성에 실패했습니다."

        admin.table("profiles").insert({
            "user_id": created_user.id,
            "role": "student",
            "student_code": student_code,
            "display_name": display_name
        }).execute()

        return True, "학생 계정이 등록되었습니다."

    except Exception:
        if created_user:
            try:
                admin.auth.admin.delete_user(created_user.id)
            except Exception:
                pass

        return False, "계정 등록에 실패했습니다."


# --------------------------------
# Teacher PIN Authentication
# --------------------------------

def verify_teacher_pin(pin):
    expected = str(st.secrets.get("TEACHER_PIN", ""))

    if not expected:
        return False

    return hmac.compare_digest(
        str(pin).encode("utf-8"),
        expected.encode("utf-8")
    )


def require_teacher():
    if not st.session_state.get("teacher_authenticated"):
        raise PermissionError("교사 인증이 필요합니다.")


# --------------------------------
# Save Learning Progress
# --------------------------------

def save_student_progress(progress):
    client = st.session_state.get("supabase")
    user = st.session_state.get("user")

    if not client or not user:
        raise PermissionError("학생 로그인이 필요합니다.")

    client.table("user_progress").upsert(
        {
            "user_id": user.id,
            "progress": progress,
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat()
        },
        on_conflict="user_id"
    ).execute()


def load_student_progress():
    client = st.session_state.get("supabase")
    user = st.session_state.get("user")

    if not client or not user:
        return {}

    result = (
        client.table("user_progress")
        .select("progress")
        .eq("user_id", user.id)
        .limit(1)
        .execute()
    )

    if result.data:
        return result.data[0].get("progress") or {}

    return {}


# --------------------------------
# Save Learning Records
# --------------------------------

def save_learning_record(
    activity_name,
    event_type,
    score=None,
    max_score=None,
    details=None
):
    client = st.session_state.get("supabase")
    user = st.session_state.get("user")

    if not client or not user:
        raise PermissionError("학생 로그인이 필요합니다.")

    client.table("learning_records").insert({
        "user_id": user.id,
        "activity_name": activity_name,
        "event_type": event_type,
        "score": score,
        "max_score": max_score,
        "details": details or {}
    }).execute()


# --------------------------------
# Teacher Data Retrieval
# --------------------------------

def fetch_rows(table_name, order_column, student_only=False):
    require_teacher()

    admin = get_supabase_admin()
    rows = []
    offset = 0
    page_size = 500

    while True:
        query = admin.table(table_name).select("*")

        if student_only:
            query = query.eq("role", "student")

        result = (
            query.order(order_column)
            .range(offset, offset + page_size - 1)
            .execute()
        )

        batch = result.data or []
        rows.extend(batch)

        if len(batch) < page_size:
            break

        offset += page_size

    return rows


def fetch_all_students():
    return fetch_rows(
        "profiles", "user_id", student_only=True
    )


def fetch_student_logs():
    return fetch_rows("learning_records", "id")


def fetch_all_progress():
    return fetch_rows("user_progress", "user_id")


def fetch_guestbook():
    return fetch_rows("guestbook", "id")
