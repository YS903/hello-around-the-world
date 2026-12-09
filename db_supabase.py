
import streamlit as st
from supabase import create_client


@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


# Teacher login: Gmail + password
def login_teacher(email, password):
    try:
        supabase = get_supabase()

        response = supabase.auth.sign_in_with_password({
            "email": email.strip(),
            "password": password
        })

        user = response.user

        result = (
            supabase.table("profiles")
            .select("*")
            .eq("user_id", user.id)
            .execute()
        )

        if not result.data:
            return False, None, "Teacher profile not found."

        profile = result.data[0]

        if profile.get("role") != "teacher":
            return False, None, "This account is not a teacher account."

        return True, {
            "name": profile.get("display_name", "Teacher"),
            "role": "teacher"
        }, "Teacher login successful."

    except Exception as e:
        return False, None, str(e)


# Student login: student ID + password
def login_student(student_code, password):
    try:
        supabase = get_supabase()

        email = f"{student_code.strip().lower()}@students.example.invalid"

        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        user = response.user

        result = (
            supabase.table("profiles")
            .select("*")
            .eq("user_id", user.id)
            .execute()
        )

        if not result.data:
            return False, None, "Student profile not found."

        profile = result.data[0]

        if profile.get("role") != "student":
            return False, None, "This account is not a student account."

        return True, {
            "student_id": profile["student_code"],
            "name": profile["display_name"],
            "role": "student"
        }, "Login successful."

    except Exception as e:
        return False, None, str(e)


# Student first registration
def register_student(student_code, display_name, password):
    try:
        supabase = get_supabase()

        student_code = student_code.strip()
        display_name = display_name.strip()

        if not student_code or not display_name or not password:
            return False, "Please fill in all fields."

        email = f"{student_code.lower()}@students.example.invalid"

        response = supabase.auth.sign_up({
            "email": email,
            "password": password
        })

        if not response.user:
            return False, "Registration failed."

        supabase.table("profiles").insert({
            "user_id": response.user.id,
            "role": "student",
            "student_code": student_code,
            "display_name": display_name
        }).execute()

        return True, "Account created successfully."

    except Exception as e:
        return False, str(e)

