from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pandas as pd
import streamlit as st

import db_supabase

st.set_page_config(
    page_title="교사용 관리 페이지 | Hello Around the World",
    page_icon="👩‍🏫",
    layout="wide",
)

DIFFICULTY_LEVELS = ["Easy", "Normal", "Challenge"]


def _get_supabase_client():
    """db_supabase에 클라이언트가 있으면 재사용하고, 없으면 secrets로 생성합니다."""
    if hasattr(db_supabase, "get_supabase") and callable(db_supabase.get_supabase):
        return db_supabase.get_supabase()
    if hasattr(db_supabase, "supabase") and db_supabase.supabase is not None:
        return db_supabase.supabase

    url = st.secrets.get("SUPABASE_URL") or st.secrets.get("supabase_url")
    key = st.secrets.get("SUPABASE_KEY") or st.secrets.get("supabase_key")
    if url and key:
        try:
            from supabase import create_client

            return create_client(url, key)
        except Exception:
            return None
    return None


def load_students() -> list[dict[str, Any]]:
    if hasattr(db_supabase, "fetch_all_students") and callable(db_supabase.fetch_all_students):
        try:
            data = db_supabase.fetch_all_students()
            if isinstance(data, list):
                return data
        except Exception:
            pass

    sb = _get_supabase_client()
    if sb is not None:
        try:
            res = sb.table("students").select("*").order("student_id").execute()
            return res.data or []
        except Exception:
            pass

    return st.session_state.get("local_students", [])


def load_logs() -> list[dict[str, Any]]:
    if hasattr(db_supabase, "fetch_student_logs") and callable(db_supabase.fetch_student_logs):
        try:
            data = db_supabase.fetch_student_logs()
            if isinstance(data, list):
                return data
        except Exception:
            pass

    sb = _get_supabase_client()
    if sb is not None:
        try:
            res = sb.table("student_logs").select("*").order("created_at", desc=True).execute()
            return res.data or []
        except Exception:
            pass

    return st.session_state.get("local_logs", [])


def add_student_record(student_id: str, name: str, difficulty: str = "Normal", password: str = "1234") -> tuple[bool, str]:
    student_id = student_id.strip()
    name = name.strip()
    if not student_id or not name:
        return False, "학번과 이름을 모두 입력해 주세요."

    if hasattr(db_supabase, "create_student") and callable(db_supabase.create_student):
        try:
            db_supabase.create_student(student_id=student_id, name=name, difficulty=difficulty, password=password)
            return True, f"'{student_id} - {name}' 학생이 추가되었습니다."
        except TypeError:
            try:
                db_supabase.create_student(student_id, name)
                update_student_difficulty(student_id, difficulty)
                return True, f"'{student_id} - {name}' 학생이 추가되었습니다."
            except Exception as e:
                return False, f"학생 추가 실패: {e}"
        except Exception as e:
            return False, f"학생 추가 실패: {e}"

    sb = _get_supabase_client()
    payload = {
        "student_id": student_id,
        "name": name,
        "difficulty": difficulty,
        "password": password,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    if sb is not None:
        try:
            sb.table("students").insert(payload).execute()
            return True, f"'{student_id} - {name}' 학생이 Supabase에 추가되었습니다."
        except Exception:
            # difficulty 또는 password 컬럼이 없는 스키마 대비 최소 필드 재시도
            try:
                sb.table("students").insert({"student_id": student_id, "name": name}).execute()
                st.session_state.setdefault("difficulty_overrides", {})[student_id] = difficulty
                return True, f"'{student_id} - {name}' 학생이 추가되었습니다."
            except Exception as e2:
                return False, f"학생 추가 실패: {e2}"

    local_students = st.session_state.setdefault("local_students", [])
    if any(str(s.get("student_id")) == student_id for s in local_students):
        return False, "이미 존재하는 학번입니다."
    local_students.append(payload)
    return True, f"'{student_id} - {name}' 학생이 추가되었습니다."


def delete_student_record(student_id: str) -> tuple[bool, str]:
    student_id = str(student_id).strip()
    if not student_id:
        return False, "삭제할 학생을 선택해 주세요."

    if hasattr(db_supabase, "delete_student") and callable(db_supabase.delete_student):
        try:
            db_supabase.delete_student(student_id)
            return True, f"학번 '{student_id}' 학생 계정이 삭제되었습니다."
        except Exception as e:
            return False, f"학생 삭제 실패: {e}"

    sb = _get_supabase_client()
    if sb is not None:
        try:
            sb.table("student_logs").delete().eq("student_id", student_id).execute()
            sb.table("students").delete().eq("student_id", student_id).execute()
            return True, f"학번 '{student_id}' 학생 계정이 삭제되었습니다."
        except Exception as e:
            return False, f"학생 삭제 실패: {e}"

    st.session_state["local_students"] = [
        s for s in st.session_state.get("local_students", []) if str(s.get("student_id")) != student_id
    ]
    return True, f"학번 '{student_id}' 학생 계정이 삭제되었습니다."


def update_student_difficulty(student_id: str, difficulty: str) -> tuple[bool, str]:
    student_id = str(student_id).strip()
    st.session_state.setdefault("difficulty_overrides", {})[student_id] = difficulty

    if hasattr(db_supabase, "update_student_difficulty") and callable(db_supabase.update_student_difficulty):
        try:
            db_supabase.update_student_difficulty(student_id, difficulty)
            return True, f"'{student_id}' 학생의 난이도가 '{difficulty}'로 변경되었습니다."
        except Exception as e:
            return False, f"난이도 저장 중 오류: {e}"

    sb = _get_supabase_client()
    if sb is not None:
        try:
            sb.table("students").update({"difficulty": difficulty}).eq("student_id", student_id).execute()
            return True, f"'{student_id}' 학생의 난이도가 '{difficulty}'로 저장되었습니다."
        except Exception:
            return True, f"'{student_id}' 학생 난이도가 '{difficulty}'로 적용되었습니다. (DB 컬럼 추가 시 영구 저장)"

    for s in st.session_state.get("local_students", []):
        if str(s.get("student_id")) == student_id:
            s["difficulty"] = difficulty
    return True, f"'{student_id}' 학생 난이도가 '{difficulty}'로 적용되었습니다."


def compute_progress_summary(students_df: pd.DataFrame, logs_df: pd.DataFrame) -> pd.DataFrame:
    """학생별 활동 수, 퀴즈 횟수, 최고/평균 점수 및 추정 진도율을 계산합니다."""
    overrides = st.session_state.get("difficulty_overrides", {})
    rows: list[dict[str, Any]] = []

    if students_df.empty:
        return pd.DataFrame(
            columns=["student_id", "name", "difficulty", "activity_count", "quiz_count", "best_score_pct", "progress_pct"]
        )

    for _, s_row in students_df.iterrows():
        sid = str(s_row.get("student_id", ""))
        sname = str(s_row.get("name", ""))
        diff = overrides.get(sid) or s_row.get("difficulty") or "Normal"

        s_logs = logs_df[logs_df["student_id"].astype(str) == sid] if not logs_df.empty and "student_id" in logs_df.columns else pd.DataFrame()
        act_cnt = int(len(s_logs))

        quiz_rows = s_logs[s_logs.get("activity_type") == "quiz"] if not s_logs.empty and "activity_type" in s_logs.columns else pd.DataFrame()
        quiz_cnt = int(len(quiz_rows))

        ratios: list[float] = []
        if not quiz_rows.empty and "detail" in quiz_rows.columns:
            for d in quiz_rows["detail"]:
                if isinstance(d, dict):
                    try:
                        sc = float(d.get("score", 0))
                        tot = float(d.get("total", 0))
                        if tot > 0:
                            ratios.append(max(0.0, min(1.0, sc / tot)))
                    except Exception:
                        pass

        best_pct = round(max(ratios) * 100, 1) if ratios else 0.0

        # 활동 로그 수와 퀴즈 성과를 결합한 학습 진도율 계산 (최대 100%)
        activity_score = min(act_cnt * 10, 60)
        quiz_bonus = best_pct * 0.4
        progress_pct = round(min(100.0, activity_score + quiz_bonus), 1) if act_cnt > 0 else 0.0

        rows.append(
            {
                "student_id": sid,
                "name": sname,
                "difficulty": diff,
                "activity_count": act_cnt,
                "quiz_count": quiz_cnt,
                "best_score_pct": best_pct,
                "progress_pct": progress_pct,
            }
        )

    return pd.DataFrame(rows)


def render_teacher_login() -> None:
    st.title("🔐 교사용 전용 로그인")
    st.caption("교사용 비밀번호를 입력하면 학생 화면이 아닌 **교사용 관리 페이지**로 접속합니다.")

    configured_pw = st.secrets.get("teacher_password", "")
    if not configured_pw:
        st.warning("`.streamlit/secrets.toml`에 `teacher_password`가 설정되어 있지 않습니다.")

    with st.form("teacher_login_form"):
        entered_pw = st.text_input("교사용 비밀번호", type="password")
        submitted = st.form_submit_button("교사용 페이지 접속", type="primary")

    if submitted:
        if configured_pw and entered_pw == configured_pw:
            st.session_state["teacher_authenticated"] = True
            st.session_state["user_role"] = "teacher"
            st.rerun()
        else:
            st.error("비밀번호가 올바르지 않습니다.")


# 1. 교사 인증 게이트 (학생 화면과 완전 분리)
if not st.session_state.get("teacher_authenticated"):
    render_teacher_login()
    st.stop()

# 2. 교사용 사이드바
with st.sidebar:
    st.markdown("### 👩‍🏫 교사용 관리 모드")
    st.caption("학생 학습 화면과 분리된 교사 전용 화면입니다.")
    if st.button("🔄 데이터 새로고침", use_container_width=True):
        st.rerun()
    if st.button("🚪 교사용 로그아웃", use_container_width=True):
        st.session_state["teacher_authenticated"] = False
        st.session_state.pop("user_role", None)
        st.rerun()

st.title("👩‍🏫 교사용 학생 관리 및 학습 진도 대시보드")
st.caption("학생 계정 추가·삭제, 학생별 개별 난이도 조절, 학습 진도 및 퀴즈 기록을 한곳에서 관리합니다.")

students_df = pd.DataFrame(load_students())
logs_df = pd.DataFrame(load_logs())

if not students_df.empty and "student_id" in students_df.columns:
    students_df["student_id"] = students_df["student_id"].astype(str)
if not logs_df.empty and "student_id" in logs_df.columns:
    logs_df["student_id"] = logs_df["student_id"].astype(str)

summary_df = compute_progress_summary(students_df, logs_df)

# 3. 상단 핵심 요약 지표
avg_progress = round(float(summary_df["progress_pct"].mean()), 1) if not summary_df.empty else 0.0
quiz_total = int((logs_df["activity_type"] == "quiz").sum()) if not logs_df.empty and "activity_type" in logs_df.columns else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("등록 학생 수", f"{len(students_df)}명")
m2.metric("평균 학습 진도", f"{avg_progress}%")
m3.metric("전체 활동 로그", f"{len(logs_df)}건")
m4.metric("퀴즈 제출 수", f"{quiz_total}건")

st.divider()

# 4. 교사용 메인 탭 구성
tab_progress, tab_difficulty, tab_roster, tab_logs = st.tabs(
    [
        "📈 학생 학습 진도",
        "🎚️ 개별 난이도 설정",
        "👥 학생 추가·삭제 관리",
        "📋 활동·퀴즈 기록",
    ]
)

# [탭 1] 학생 학습 진도
with tab_progress:
    st.subheader("학생별 학습 진도 현황")
    if summary_df.empty:
        st.info("등록된 학생이 없습니다. '학생 추가·삭제 관리' 탭에서 학생을 먼저 추가해 주세요.")
    else:
        search_q = st.text_input("학번 또는 이름 검색", placeholder="예: 10101 또는 하준").strip()
        view_df = summary_df.copy()
        if search_q:
            view_df = view_df[
                view_df["student_id"].str.contains(search_q, case=False, na=False)
                | view_df["name"].str.contains(search_q, case=False, na=False)
            ]

        st.dataframe(
            view_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "student_id": "학번",
                "name": "이름",
                "difficulty": "현재 난이도",
                "activity_count": "활동 수",
                "quiz_count": "퀴즈 응시 수",
                "best_score_pct": st.column_config.NumberColumn("최고 정답률(%)", format="%.1f%%"),
                "progress_pct": st.column_config.ProgressColumn(
                    "학습 진도율",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
            },
        )

# [탭 2] 학생별 개별 난이도 조절
with tab_difficulty:
    st.subheader("학생별 개별 난이도 조절")
    st.caption("학생 수준에 맞춰 난이도를 지정하면 해당 학생의 학습 난이도 설정으로 반영됩니다.")

    if students_df.empty:
        st.info("난이도를 조절할 학생이 없습니다.")
    else:
        col_left, col_right = st.columns([1.2, 1.8])
        overrides = st.session_state.setdefault("difficulty_overrides", {})

        with col_left:
            student_labels = [
                f"{row['student_id']} - {row['name']}" for _, row in students_df.iterrows()
            ]
            chosen_label = st.selectbox("대상 학생 선택", student_labels)
            target_sid = chosen_label.split(" - ", 1)[0].strip()

            current_row = students_df[students_df["student_id"] == target_sid].iloc[0]
            current_diff = overrides.get(target_sid) or current_row.get("difficulty") or "Normal"
            default_idx = DIFFICULTY_LEVELS.index(current_diff) if current_diff in DIFFICULTY_LEVELS else 1

            selected_diff = st.radio(
                "적용할 난이도 선택",
                DIFFICULTY_LEVELS,
                index=default_idx,
                horizontal=True,
                help="Easy: 기초 문항·힌트 강화 / Normal: 기본 교과 수준 / Challenge: 심화·응용 중심",
            )

            if st.button("난이도 저장", type="primary", use_container_width=True):
                ok, msg = update_student_difficulty(target_sid, selected_diff)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

        with col_right:
            st.markdown("**학생별 난이도 지정 현황**")
            diff_table = summary_df[["student_id", "name", "difficulty", "progress_pct"]].copy()
            st.dataframe(diff_table, use_container_width=True, hide_index=True)

# [탭 3] 학생 추가 및 삭제 관리
with tab_roster:
    st.subheader("학생 계정 추가 및 삭제")
    c_add, c_del = st.columns(2)

    with c_add:
        st.markdown("#### ➕ 새 학생 추가")
        with st.form("add_student_form", clear_on_submit=True):
            new_sid = st.text_input("학번", placeholder="예: 10105")
            new_name = st.text_input("학생 이름", placeholder="예: 김민지")
            new_diff = st.selectbox("초기 난이도", DIFFICULTY_LEVELS, index=1)
            new_pw = st.text_input("초기 비밀번호", value="1234", type="password")
            add_submitted = st.form_submit_button("학생 추가", type="primary")

        if add_submitted:
            ok, msg = add_student_record(new_sid, new_name, new_diff, new_pw)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with c_del:
        st.markdown("#### 🗑️ 기존 학생 삭제")
        if students_df.empty:
            st.info("삭제할 학생이 없습니다.")
        else:
            del_labels = [
                f"{row['student_id']} - {row['name']}" for _, row in students_df.iterrows()
            ]
            del_target = st.selectbox("삭제할 학생 선택", del_labels, key="delete_student_select")
            del_sid = del_target.split(" - ", 1)[0].strip()
            confirm_del = st.checkbox("해당 학생 계정 및 관련 기록 삭제에 동의합니다.", key="confirm_delete_cb")

            if st.button("선택한 학생 삭제", type="secondary", disabled=not confirm_del):
                ok, msg = delete_student_record(del_sid)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    st.markdown("#### 등록 학생 명단")
    if students_df.empty:
        st.info("등록된 학생이 없습니다.")
    else:
        st.dataframe(students_df, use_container_width=True, hide_index=True)

# [탭 4] 활동 및 퀴즈 기록 조회
with tab_logs:
    st.subheader("학생 활동 로그 및 퀴즈 기록")
    if logs_df.empty:
        st.info("아직 저장된 활동 기록이 없습니다.")
    else:
        enriched_logs = logs_df.copy()
        if not students_df.empty and "name" in students_df.columns:
            name_map = dict(zip(students_df["student_id"], students_df["name"]))
            enriched_logs["student_name"] = enriched_logs["student_id"].map(name_map).fillna("(미등록 학번)")
        else:
            enriched_logs["student_name"] = "(미등록 학번)"

        f1, f2 = st.columns(2)
        filter_students = ["전체"] + [f"{r['student_id']} - {r['name']}" for _, r in students_df.iterrows()]
        filter_types = ["전체"] + (
            sorted(enriched_logs["activity_type"].dropna().astype(str).unique().tolist())
            if "activity_type" in enriched_logs.columns
            else []
        )

        with f1:
            sel_stu = st.selectbox("학생 필터", filter_students, key="log_stu_filter")
        with f2:
            sel_act = st.selectbox("활동 유형 필터", filter_types, key="log_act_filter")

        if sel_stu != "전체":
            target_id = sel_stu.split(" - ", 1)[0].strip()
            enriched_logs = enriched_logs[enriched_logs["student_id"] == target_id]
        if sel_act != "전체" and "activity_type" in enriched_logs.columns:
            enriched_logs = enriched_logs[enriched_logs["activity_type"].astype(str) == sel_act]

        cols = [c for c in ["created_at", "student_id", "student_name", "activity_type", "detail"] if c in enriched_logs.columns]
        st.dataframe(enriched_logs[cols], use_container_width=True, hide_index=True)

        csv_data = enriched_logs[cols].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 필터링된 기록 CSV 다운로드",
            data=csv_data,
            file_name="teacher_student_logs.csv",
            mime="text/csv",
        )