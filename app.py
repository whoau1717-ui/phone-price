import streamlit as st
import pandas as pd
from io import BytesIO
import easyocr
from PIL import Image
import numpy as np

st.set_page_config(page_title="휴대폰 가격 비교", layout="wide")
st.title("📱 휴대폰 가격 비교 + OCR")
st.caption("엑셀 업로드 + 사진 OCR (API 없음)")

# OCR 리더 (한 번만 로드)
@st.cache_resource
def load_reader():
    return easyocr.Reader(['ko', 'en'], gpu=False)

reader = load_reader()

tab1, tab2 = st.tabs(["📊 엑셀 단가표", "📷 사진 OCR"])

with tab1:
    st.subheader("엑셀 단가표")
    uploaded_file = st.file_uploader("단가표 엑셀 올리기", type=["xlsx", "xls"])
    if uploaded_file:
        df = pd.read_excel(uploaded_file)
        edited_df = st.data_editor(df, num_rows="dynamic", use_container_width=True, height=500)
        
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            edited_df.to_excel(writer, index=False)
        buffer.seek(0)
        st.download_button("수정한 파일 다운로드", buffer, "수정된_단가표.xlsx")

with tab2:
    st.subheader("사진에서 글자 읽기")
    uploaded_image = st.file_uploader("가격표 사진 올리기", type=["png", "jpg", "jpeg"], key="ocr")
    if uploaded_image:
        image = Image.open(uploaded_image)
        st.image(image, width=400)
        
        if st.button("OCR 실행"):
            with st.spinner("글자 읽는 중... (처음엔 조금 걸려요)"):
                img_array = np.array(image)
                results = reader.readtext(img_array)
                text = "\n".join([res[1] for res in results])
                st.text_area("추출된 글자", text, height=300)
