import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False


def load_data(file):
    try:
        df = pd.read_excel(file, skiprows=12)
        df.columns = [c.strip() for c in df.columns]

        if '거래금액(만원)' in df.columns:
            df['거래금액(만원)'] = df['거래금액(만원)'].astype(str).str.replace(',', '').astype(float)

        if '전용면적(㎡)' in df.columns:
            df['전용면적(㎡)'] = pd.to_numeric(df['전용면적(㎡)'], errors='coerce')

        if '거래금액(만원)' in df.columns and '전용면적(㎡)' in df.columns:
            df['m2당금액'] = df['거래금액(만원)'] / df['전용면적(㎡)']

        if '계약년월' in df.columns:
            temp_ym = pd.to_numeric(df['계약년월'], errors='coerce')
            df['계약월'] = (temp_ym % 100).fillna(0).astype(int)

        return df[df['계약월'] > 0]
    except:
        return None


st.title("🏙️ 부동산 실거래가 분석 대시보드")

uploaded_file = st.file_uploader("엑셀 파일을 업로드하세요", type=['xlsx'])

if uploaded_file:
    data = load_data(uploaded_file)

    if data is not None:
        st.sidebar.header("🔍 필터 설정")
        si = st.sidebar.text_input("시 (예: 서울)")
        gu = st.sidebar.text_input("구 (예: 강남구)")
        dong = st.sidebar.text_input("동 (예: 역삼동)")
        apt = st.sidebar.text_input("아파트명")
        area = st.sidebar.number_input("전용면적(㎡) 기준", value=0.0)

        filtered = data.copy()
        if si: filtered = filtered[filtered['시군구'].str.contains(si, na=False)]
        if gu: filtered = filtered[filtered['시군구'].str.contains(gu, na=False)]
        if dong: filtered = filtered[filtered['시군구'].str.contains(dong, na=False)]
        if apt: filtered = filtered[filtered['단지명'].str.contains(apt, na=False)]
        if area > 0:
            filtered = filtered[(filtered['전용면적(㎡)'] >= area - 1.0) &
                                (filtered['전용면적(㎡)'] <= area + 1.0)]

        if not filtered.empty:
            col1, col2 = st.columns(2)
            col1.metric("총 거래 건수", f"{len(filtered):,} 건")
            col2.metric("평균 거래 금액", f"{filtered['거래금액(만원)'].mean():,.0f} 만원")

            stats = filtered.groupby('계약월').agg({
                '거래금액(만원)': ['count', 'mean', 'median'],
                'm2당금액': 'mean'
            }).reindex(range(1, 13))

            fig, axes = plt.subplots(2, 2, figsize=(12, 10))

            axes[0, 0].bar(stats.index, stats[('거래금액(만원)', 'count')], color='skyblue')
            axes[0, 0].set_title('월별 거래 건수')

            axes[0, 1].plot(stats.index, stats[('거래금액(만원)', 'mean')], marker='o', color='red')
            axes[0, 1].set_title('월별 평균 금액(만원)')

            axes[1, 0].plot(stats.index, stats[('거래금액(만원)', 'median')], marker='s', color='green')
            axes[1, 0].set_title('월별 중위 금액(만원)')

            axes[1, 1].plot(stats.index, stats[('m2당금액', 'mean')], marker='d', color='purple')
            axes[1, 1].set_title('월별 m²당 금액(만원)')

            for ax in axes.flat:
                ax.set_xticks(range(1, 13))

            st.pyplot(fig)
        else:
            st.warning("조건에 맞는 데이터가 없습니다.")