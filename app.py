import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from io import BytesIO
from PIL import Image
import easyocr
import numpy as np

st.set_page_config(page_title="휴대폰 단가 계산", layout="wide")
st.title("📱 휴대폰 단가 계산 (요금제별)")
st.caption("구글 시트 연동 + 추가 정책")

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

@st.cache_resource
def load_ocr():
    return easyocr.Reader(['ko', 'en'], gpu=False)

def ocr_to_dataframe(results, y_threshold=20):
    """OCR 결과를 위치 기준으로 표 형태로 변환"""
    if not results:
        return pd.DataFrame()
    
    # (y중심, x중심, 텍스트) 리스트
    items = []
    for (bbox, text, conf) in results:
        ys = [p[1] for p in bbox]
        xs = [p[0] for p in bbox]
        y_center = sum(ys) / len(ys)
        x_center = sum(xs) / len(xs)
        items.append((y_center, x_center, text))
    
    # y좌표로 행 그룹화
    items.sort(key=lambda x: x[0])
    rows = []
    current_row = []
    current_y = None
    
    for y, x, text in items:
        if current_y is None or abs(y - current_y) < y_threshold:
            current_row.append((x, text))
            if current_y is None:
                current_y = y
        else:
            if current_row:
                current_row.sort(key=lambda t: t[0])  # x순 정렬
                rows.append([t[1] for t in current_row])
            current_row = [(x, text)]
            current_y = y
    
    if current_row:
        current_row.sort(key=lambda t: t[0])
        rows.append([t[1] for t in current_row])
    
    # 열 수 맞추기
    if rows:
        max_cols = max(len(r) for r in rows)
        for r in rows:
            r.extend([''] * (max_cols - len(r)))
        return pd.DataFrame(rows)
    return pd.DataFrame()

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

tab1, tab2, tab3 = st.tabs(["📊 시트 데이터", "📷 추가 정책 (텍스트/사진)", "💡 계산"])

with tab1:
    st.subheader("원본 시트 데이터")
    st.dataframe(df, use_container_width=True, height=500)

with tab2:
    st.subheader("추가 정책 입력")
    policy_text = st.text_area("텍스트로 추가 정책 붙여넣기", height=150)
    uploaded_img = st.file_uploader("또는 정책 사진 올리기", type=["png", "jpg", "jpeg"])
    
    if uploaded_img:
        image = Image.open(uploaded_img)
        st.image(image, width=400)
        if st.button("사진에서 글자 읽기 (표 형태로)"):
            reader = load_ocr()
            with st.spinner("읽는 중... (표 형태로 정리합니다)"):
                results = reader.readtext(np.array(image))
                ocr_df = ocr_to_dataframe(results)
                if not ocr_df.empty:
                    st.success("표 형태로 정리됨")
                    st.dataframe(ocr_df, use_container_width=True)
                    # 텍스트도 함께 저장
                    policy_text = ocr_df.to_string(index=False)
                else:
                    st.warning("표로 변환하지 못했습니다. 원본 텍스트:")
                    text = "\n".join([r[1] for r in results])
                    st.text_area("OCR 원본", text, height=200)

    if policy_text:
        st.info("추가 정책이 입력되었습니다.")

with tab3:
    st.subheader("간단 계산 예시")
    st.write("시트 데이터와 추가 정책을 바탕으로 계산 로직을 여기에 추가할 수 있습니다.")
    st.dataframe(df.head(20), use_container_width=True)
    st.caption("원하는 계산 방식(예: 특정 요금제 열 합산)을 알려주시면 정교하게 넣을게요.")
