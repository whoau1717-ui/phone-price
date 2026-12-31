import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import date

st.set_page_config(page_title="휴대폰 단가 계산", layout="wide")
st.title("📱 휴대폰 단가 계산")
st.caption("시트 연동 + 기간 한정 추가 정책")

SHEET_URL = "https://docs.google.com/spreadsheets/d/1foB1-mkbu8YEpxBo9hXHXWTI_pWNmfkIBvowNudK92k/edit"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

@st.cache_resource
def get_client():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], scopes=SCOPES
    )
    return gspread.authorize(creds)

try:
    client = get_client()
    spreadsheet = client.open_by_url(SHEET_URL)
    worksheet = spreadsheet.sheet1
    data = worksheet.get_all_values()
    df = pd.DataFrame(data)
    st.success(f"시트 연결 성공 · {df.shape[0]}행 × {df.shape[1]}열")
except Exception as e:
    st.error(f"시트 연결 오류: {e}")
    st.stop()

tab1, tab2 = st.tabs(["📊 시트 데이터", "📅 기간 추가 정책"])

with tab1:
    st.subheader("시트 데이터")
    st.dataframe(df, use_container_width=True, height=500)

with tab2:
    st.subheader("기간 한정 추가 정책")
    col1, col2 = st.columns(2)
    with col1:
        start = st.date_input("시작일", value=date.today())
    with col2:
        end = st.date_input("종료일", value=date.today())
    
    policy = st.text_area("정책 내용", height=120)
    
    today = date.today()
    if start <= today <= end:
        st.success("✅ 현재 유효한 정책입니다.")
    else:
        st.warning("⚠️ 기간이 유효하지 않습니다. (자동 종료)")
    
    if policy:
        st.info(f"입력된 정책: {policy}")
