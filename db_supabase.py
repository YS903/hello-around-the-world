
import streamlit as st
from supabase import create_client


@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )


# Student login
def login_student(student_code, password):
    try:
        supabase = get_supabase()

        email = f"{student_code.strip().lower()}@students.example.invalid"

        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        user = response.user

        profile_response = (
            supabase.table("profiles")
            .select("*")
            .eq("user_id", user.id)
            .execute()
        )

        if not profile_response.data:
            return False, None, "Student profile not found."

        profile = profile_response.data[0]

        student_info = {
            "student_id": profile["student_code"],
            "name": profile["display_name"]
        }

        return True, student_info, "Login successful."

    except Exception as e:
        return False, None, str(e)


# Student registration
def register_student(student_code, password, display_name):
    try:
        supabase = get_supabase()

        email = f"{student_code.strip().lower()}@students.example.invalid"

        response = supabase.auth.sign_up({
            "email": email,
            "password": password
        })

        if not response.user:
            return False, "Registration failed."

        supabase.table("profiles").insert({
            "user_id": response.user.id,
            "role": "student",
            "student_code": student_code.strip(),
            "display_name": display_name.strip()
        }).execute()

        return True, "Registration successful."

    except Exception as e:
        return False, str(e)
