import streamlit as st
from supabase import create_client


# --------------------------------------------------
# Supabase Connection
# --------------------------------------------------

@st.cache_resource
def get_supabase():
    """일반 사용자 인증용 클라이언트"""
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


def get_supabase_admin():
    """관리자 작업용 클라이언트"""
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SECRET_KEY"]
    )


# --------------------------------------------------
# Connection Test
# --------------------------------------------------

def test_supabase_connection():
    try:
        admin = get_supabase_admin()

        admin.table("profiles").select(
            "user_id"
        ).limit(1).execute()

        return True, "Admin connection successful."

    except Exception as e:
        return False, str(e)


# --------------------------------------------------
# Teacher Login
# --------------------------------------------------

def login_teacher(email, password):
    try:
        supabase = get_supabase()

        response = supabase.auth.sign_in_with_password({
            "email": email.strip(),
            "password": password
        })

        user = response.user

        admin = get_supabase_admin()

        result = (
            admin.table("profiles")
            .select("*")
            .eq("user_id", user.id)
            .execute()
        )

        if not result.data:
            return False, None, "Teacher profile not found."

        profile = result.data[0]

        if profile.get("role") != "teacher":
            return False, None, "This account is not a teacher account."

        teacher_info = {
            "student_id": "",
            "name": profile["display_name"],
            "role": "teacher"
        }

        return True, teacher_info, "Teacher login successful."

    except Exception as e:
        return False, None, str(e)


# --------------------------------------------------
# Student Login
# --------------------------------------------------

def login_student(student_code, password):
    try:
        student_code = student_code.strip()
        email = f"{student_code.lower()}@students.example.invalid"

        supabase = get_supabase()

        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        user = response.user

        admin = get_supabase_admin()

        result = (
            admin.table("profiles")
            .select("*")
            .eq("user_id", user.id)
            .execute()
        )

        if not result.data:
            return False, None, "Student profile not found."

        profile = result.data[0]

        if profile.get("role") != "student":
            return False, None, "This is not a student account."

        student_info = {
            "student_id": profile["student_code"],
            "name": profile["display_name"],
            "role": "student"
        }

        return True, student_info, "Login successful."

    except Exception as e:
        return False, None, str(e)


# --------------------------------------------------
# Student Registration
# --------------------------------------------------

def register_student(student_code, display_name, password):
    try:
        student_code = student_code.strip()
        display_name = display_name.strip()

        if not student_code or not display_name or not password:
            return False, "Please fill in all fields."

        if len(password) < 6:
            return False, "Password must be at least 6 characters."

        admin = get_supabase_admin()

        # Check duplicate student ID
        existing = (
            admin.table("profiles")
            .select("student_code")
            .eq("student_code", student_code)
            .execute()
        )

        if existing.data:
            return False, "This student ID is already registered."

        # Create authentication account
        email = f"{student_code.lower()}@students.example.invalid"

        response = admin.auth.admin.create_user({
            "email": email,
            "password": password,
            "email_confirm": True
        })

        user = response.user

        if not user:
            return False, "Account creation failed."

        # Save student profile
        admin.table("profiles").insert({
            "user_id": user.id,
            "role": "student",
            "student_code": student_code,
            "display_name": display_name
        }).execute()

        return True, "Registration successful!"

    except Exception as e:
        return False, str(e)
