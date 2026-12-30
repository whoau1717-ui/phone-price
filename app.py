import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials

st.set_page_config(page_title="휴대폰 가격 비교", layout="wide")
st.title("📱 휴대폰 가격 비교 (구글 시트)")
st.caption("구글 시트와 실시간 연동")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

@st.cache_resource
def get_client():
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=SCOPES
    )
    return gspread.authorize(creds)

try:
    client = get_client()
    SHEET_URL = st.secrets["sheet_url"]
    
    spreadsheet = client.open_by_url(SHEET_URL)
    worksheet = spreadsheet.sheet1
    
    data = worksheet.get_all_records()
    df = pd.DataFrame(data)
    
    st.success(f"시트에서 불러옴 · 총 {len(df)}행")
    
    edited_df = st.data_editor(
        df,
        num_rows="dynamic",
        use_container_width=True,
        height=500
    )
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 구글 시트에 저장", type="primary"):
            worksheet.clear()
            worksheet.update([edited_df.columns.tolist()] + edited_df.fillna("").values.tolist())
            st.success("시트에 저장 완료!")
            st.rerun()
    with col2:
        st.download_button(
            "📥 엑셀 다운로드",
            edited_df.to_csv(index=False).encode("utf-8-sig"),
            "단가표.csv",
            "text/csv"
        )

except Exception as e:
    import traceback
    st.error("연결 오류 발생")
    st.code(traceback.format_exc())
