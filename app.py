import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="휴대폰 단가 계산", layout="wide")
st.title("📱 휴대폰 단가 계산 (SK / KT / LG)")
st.caption("단가표 붙여넣기 → 통신사별 계산")

st.subheader("1. 단가표 붙여넣기")
pasted = st.text_area("도매 단가표 전체를 복사해서 여기에 붙여넣기", height=250)

if pasted:
    try:
        # 더 유연하게 읽기 (탭 우선, 안 되면 공백)
        try:
            df = pd.read_csv(io.StringIO(pasted), sep='\t', header=None, engine='python', on_bad_lines='skip')
        except:
            df = pd.read_csv(io.StringIO(pasted), sep=r'\s+', header=None, engine='python', on_bad_lines='skip')
        
        st.success(f"데이터 불러옴 · {df.shape[0]}행 × {df.shape[1]}열")
        
        st.subheader("2. 원본 데이터 (상위 20행)")
        st.dataframe(df.head(20), use_container_width=True)
        
        st.subheader("3. 통신사별 보기")
        tab_sk, tab_kt, tab_lg = st.tabs(["SK", "KT", "LG"])
        
        with tab_sk:
            st.write("SK 관련 데이터 (추후 열 지정)")
            st.dataframe(df.head(15))
        
        with tab_kt:
            st.write("KT 관련 데이터 (추후 열 지정)")
            st.dataframe(df.head(15))
        
        with tab_lg:
            st.write("LG 관련 데이터 (추후 열 지정)")
            st.dataframe(df.head(15))
            
    except Exception as e:
        st.error(f"처리 오류: {e}")
        st.info("엑셀에서 복사할 때 탭으로 구분되게 복사해보세요.")
else:
    st.info("위에 단가표를 붙여넣으면 정리해 드려요.")
