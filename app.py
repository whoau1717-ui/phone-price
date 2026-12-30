import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="휴대폰 가격 비교", layout="wide")
st.title("📱 휴대폰 가격 비교 프로그램")
st.caption("엑셀 단가표를 올리고 바로 수정·비교할 수 있어요")

# 파일 업로드
uploaded_file = st.file_uploader("단가표 엑셀 파일을 올려주세요 (.xlsx, .xls)", type=["xlsx", "xls"])

if uploaded_file is not None:
    try:
        df = pd.read_excel(uploaded_file)
        st.success(f"파일을 불러왔습니다! (총 {len(df)}개 행)")

        st.subheader("📋 단가표 (직접 수정 가능)")
        edited_df = st.data_editor(
            df,
            num_rows="dynamic",
            use_container_width=True,
            height=500
        )

        # 수정된 파일 다운로드
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            edited_df.to_excel(writer, index=False, sheet_name="단가표")
        buffer.seek(0)

        st.download_button(
            label="💾 수정한 단가표 다운로드",
            data=buffer,
            file_name="수정된_단가표.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # 간단한 비교 기능
        if len(edited_df) > 0:
            st.subheader("🔍 빠른 비교")
            cols = edited_df.columns.tolist()
            if cols:
                selected_col = st.selectbox("비교할 열 선택", cols)
                st.dataframe(edited_df[[selected_col]].describe(), use_container_width=True)

    except Exception as e:
        st.error(f"파일을 읽는 중 오류가 발생했습니다: {e}")
else:
    st.info("👆 엑셀 단가표 파일을 올려주세요.")
    st.markdown("""
    **사용 방법**
    1. 엑셀 파일 업로드
    2. 표에서 직접 가격 수정
    3. 아래 버튼으로 수정된 파일 다운로드
    """)
