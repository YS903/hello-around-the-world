
import streamlit as st
from supabase import create_client, Client


# Supabase connection
@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


# Student login
def login_student(student_id, password):
    try:
        supabase = get_supabase()

        response = (
            supabase.table("students")
            .select("*")
            .eq("student_id", str(student_id))
            .eq("password", str(password))
            .execute()
        )

        if response.data:
            return response.data[0]

        return None

    except Exception as e:
        st.error(f"Login error: {e}")
        return None


# Student registration
def register_student(student_id, password, name=""):
    try:
        supabase = get_supabase()

        response = supabase.table("students").insert({
            "student_id": str(student_id),
            "password": str(password),
            "name": str(name)
        }).execute()

        return response.data[0] if response.data else None

    except Exception as e:
        st.error(f"Registration error: {e}")
        return None
