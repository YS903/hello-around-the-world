
import streamlit as st
from supabase import create_client


# --------------------------------------------------
# Supabase Connection
# --------------------------------------------------

@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


@st.cache_resource
def get_supabase_admin():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SECRET_KEY"]
    )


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

        admin = get_supabase_admin()

        # Check whether the student account exists
        users_response = admin.auth.admin.list_users()

        matched_user = None

        for user in users_response:
            if user.email == email:
                matched_user = user
                break

        if not matched_user:
            return False, None, "Student account not found in Supabase Auth."

        # Student authentication
        supabase = get_supabase()

        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        user = response.user

        # Find student profile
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

        email = f"{student_code.lower()}@students.example.invalid"

        # Create student Auth account
        response = admin.auth.admin.create_user({
            "email": email,
            "password": password,
            "email_confirm": True
        })

        user = response.user

        if not user:
            return False, "Account creation failed."

        # Create student profile
        admin.table("profiles").insert({
            "user_id": user.id,
            "role": "student",
            "student_code": student_code,
            "display_name": display_name
        }).execute()

        return True, "Registration successful!"

    except Exception as e:
        return False, str(e)
