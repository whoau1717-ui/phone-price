import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="휴대폰 단가 계산", layout="wide")
st.title("📱 휴대폰 단가 계산 (SK / KT / LG)")
st.caption("단가표 붙여넣기 → 통신사별 계산")

st.subheader("1. 단가표 붙여넣기")
pasted = st.text_area("도매 단가표 전체를 복사해서 여기에 붙여넣기", height=200)

if pasted:
    try:
        # 탭이나 여러 공백으로 구분된 텍스트를 DataFrame으로
        df = pd.read_csv(io.StringIO(pasted), sep=r'\s+', engine='python', header=None)
        st.success(f"데이터 불러옴 · {df.shape[0]}행 × {df.shape[1]}열")
        
        st.subheader("2. 원본 데이터")
        st.dataframe(df, use_container_width=True, height=300)
        
        st.subheader("3. 통신사별 간단 정리")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### SK")
            st.info("SK 관련 열을 선택해서 계산할 수 있게 추후 추가")
            st.dataframe(df.head(10))
        
        with col2:
            st.markdown("### KT")
            st.info("KT 관련 열을 선택해서 계산할 수 있게 추후 추가")
            st.dataframe(df.head(10))
        
        with col3:
            st.markdown("### LG")
            st.info("LG 관련 열을 선택해서 계산할 수 있게 추후 추가")
            st.dataframe(df.head(10))
        
        st.subheader("4. 추가 계산 (예시)")
        if st.button("지원금 합계 계산 (예시)"):
            # 숫자 열만 골라서 합계 예시
            numeric_df = df.apply(pd.to_numeric, errors='coerce')
            st.write("숫자 열 합계:")
            st.dataframe(numeric_df.sum().to_frame("합계"))
            
    except Exception as e:
        st.error(f"붙여넣기 처리 오류: {e}")
        st.info("탭으로 구분된 텍스트나 엑셀에서 복사한 내용을 넣어주세요.")
else:
    st.info("위에 단가표를 붙여넣으면 통신사별로 정리해 드려요.")
