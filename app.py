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
        # 줄 단위로 나누기
        lines = [line.strip() for line in pasted.strip().split('\n') if line.strip()]
        
        # 각 줄을 탭 또는 여러 공백으로 분리
        rows = []
        for line in lines:
            if '\t' in line:
                rows.append(line.split('\t'))
            else:
                rows.append(line.split())
        
        # 최대 열 수에 맞춰 DataFrame 만들기
        max_cols = max(len(r) for r in rows) if rows else 0
        for r in rows:
            r.extend([''] * (max_cols - len(r)))
        
        df = pd.DataFrame(rows)
        st.success(f"데이터 불러옴 · {df.shape[0]}행 × {df.shape[1]}열")
        
        st.subheader("2. 원본 데이터 (상위 30행)")
        st.dataframe(df.head(30), use_container_width=True)
        
        st.subheader("3. 통신사별 보기")
        tab_sk, tab_kt, tab_lg = st.tabs(["SK", "KT", "LG"])
        
        with tab_sk:
            st.write("SK 관련 (모델명 등 포함된 행)")
            st.dataframe(df.head(20))
        
        with tab_kt:
            st.write("KT 관련")
            st.dataframe(df.head(20))
        
        with tab_lg:
            st.write("LG 관련")
            st.dataframe(df.head(20))
            
    except Exception as e:
        st.error(f"처리 오류: {e}")
else:
    st.info("위에 단가표를 붙여넣으면 정리해 드려요.")
