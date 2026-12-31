import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from io import BytesIO
from PIL import Image
import easyocr
import numpy as np

st.set_page_config(page_title="휴대폰 단가 계산", layout="wide")
st.title("📱 휴대폰 단가 계산 (정규화)")
st.caption("구글 시트 → 정규화 후 계산")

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

def normalize_sheet(df: pd.DataFrame) -> pd.DataFrame:
    """가로 넓은 시트를 가능한 범위에서 정규화"""
    if df.empty:
        return pd.DataFrame()
    
    # 첫 몇 행은 헤더일 가능성이 높으므로 데이터 시작 추정
    records = []
    
    # 모델명 후보 열 찾기 (보통 3~5번째 열 근처)
    for idx, row in df.iterrows():
        if idx < 5:  # 상단 헤더 스킵
            continue
        
        # 모델 코드/이름 추정 (영문+숫자 조합이 많은 셀)
        model = None
        for cell in row[:8]:
            if isinstance(cell, str) and any(c.isdigit() for c in cell) and len(cell) > 5:
                model = cell
                break
        
        if not model:
            continue
        
        # 숫자 값들을 수집 (지원금 후보)
        numbers = []
        for cell in row:
            try:
                val = float(str(cell).replace(',', '').replace('원', '').strip())
                if 0 < val < 200:  # 지원금은 보통 이 범위
                    numbers.append(val)
            except:
                pass
        
        if numbers:
            records.append({
                "모델": model,
                "지원금_개수": len(numbers),
                "지원금_목록": ", ".join(map(str, numbers[:10]))  # 상위 10개만
            })
    
    return pd.DataFrame(records)

try:
    client = get_client()
    spreadsheet = client.open_by_url(SHEET_URL)
    worksheet = spreadsheet.sheet1
    data = worksheet.get_all_values()
    raw_df = pd.DataFrame(data)
    st.success(f"시트 연결 성공 · {raw_df.shape[0]}행 × {raw_df.shape[1]}열")
except Exception as e:
    st.error(f"시트 연결 오류: {e}")
    st.stop()

normalized = normalize_sheet(raw_df)

tab1, tab2, tab3 = st.tabs(["📊 원본 시트", "🔄 정규화 데이터", "💡 계산"])

with tab1:
    st.subheader("원본 시트")
    st.dataframe(raw_df, use_container_width=True, height=400)

with tab2:
    st.subheader("정규화된 데이터 (모델별 지원금 요약)")
    if not normalized.empty:
        st.dataframe(normalized, use_container_width=True, height=400)
        st.caption(f"총 {len(normalized)}개 모델 추출")
    else:
        st.warning("정규화 결과가 없습니다. 시트 구조를 더 알려주시면 개선할게요.")

with tab3:
    st.subheader("계산 예시")
    if not normalized.empty:
        st.write("정규화된 데이터 기준 간단 통계")
        st.metric("추출된 모델 수", len(normalized))
        st.dataframe(normalized.head(15), use_container_width=True)
    else:
        st.info("정규화 데이터가 있어야 계산할 수 있습니다.")
    st.caption("원하는 계산 (특정 요금제 합산, 마진 등)을 알려주시면 추가할게요.")
