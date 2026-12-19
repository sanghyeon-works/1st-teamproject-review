import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(root)
sys.path.append(os.path.join(root, "database"))

from sidebar_utils import render_sidebar
from query import get_annual_reg_by_brand, get_available_years

st.set_page_config(page_title="연도별 분석 | Domestic Car Sales", layout="wide")

render_sidebar(active_section="brand", active_menu="연도별 분석")

st.markdown('<div style="font-size:3.5rem;font-weight:800;line-height:1.2;color:rgba(255,255,255,0.95);margin-bottom:0.5rem;">📅 연도별 분석</div>', unsafe_allow_html=True)
st.markdown('<div style="color:rgba(255,255,255,0.45);font-size:1rem;margin-bottom:1rem;">연도별 브랜드 판매량을 누적 막대차트로 비교합니다.</div>', unsafe_allow_html=True)
st.divider()

BRAND_OPTIONS = ["전체", "현대", "기아", "테슬라"]


@st.cache_data(ttl=600)
def load_all_years():
    """DB에 실제 존재하는 연도만 동적으로 조회하여 데이터 로드"""
    years = get_available_years()
    rows = []
    for yr in years:
        data = get_annual_reg_by_brand(yr)
        for row in data:
            rows.append({
                "연도":     yr,
                "기업명":   row["brand_name"],
                "등록 대수": int(row["total_reg"]),
            })
    return pd.DataFrame(rows)


try:
    df_all = load_all_years()
except Exception as e:
    st.error(f"데이터 로드 오류: {e}")
    st.stop()

if df_all.empty:
    st.info("데이터가 없습니다.")
    st.stop()

main_col, _ = st.columns([3, 2])

with main_col:
    selected_brand = st.selectbox("기업 선택", BRAND_OPTIONS)
    st.divider()

    df = df_all[df_all["기업명"] == selected_brand].copy() if selected_brand != "전체" else df_all.copy()

    if df.empty:
        st.info(f"'{selected_brand}' 데이터가 없습니다.")
        st.stop()

    # ── 누적 막대차트 ──────────────────────────────────────────
    fig = px.bar(
        df,
        x="연도",
        y="등록 대수",
        color="기업명",
        text="등록 대수",
        barmode="stack",
        labels={"연도": "연도", "기업명": "기업명", "등록 대수": "등록 대수"},
        color_discrete_map={"현대": "#10B981", "기아": "#60A5FA", "테슬라": "#F9A8D4"},
    )
    fig.update_traces(
        texttemplate="%{text:,}",
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(size=11),
    )
    fig.update_layout(
        xaxis=dict(
            tickmode="array",
            tickvals=sorted(df["연도"].unique().tolist()),
            ticktext=[str(y) for y in sorted(df["연도"].unique())],
            title="연도",
            color="rgba(255,255,255,0.7)",
            gridcolor="rgba(255,255,255,0.05)",
        ),
        yaxis=dict(
            title="판매량",
            color="rgba(255,255,255,0.7)",
            gridcolor="rgba(255,255,255,0.08)",
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", size=13),
        legend_title_text="기업명",
        legend=dict(font=dict(color="white"), bgcolor="rgba(0,0,0,0)"),
        height=480,
        margin=dict(t=30, b=40),
        uniformtext_minsize=8,
        uniformtext_mode="show",
    )
    st.plotly_chart(fig, width="stretch")

    # ── 피벗 테이블 ─────────────────────────────────────────────
    st.subheader("📋 상세 데이터")
    df_pivot = df.pivot_table(
        index="기업명", columns="연도", values="등록 대수", aggfunc="sum"
    ).reset_index()
    df_pivot.columns.name = None
    df_pivot = df_pivot.fillna(0)
    for c in df_pivot.columns:
        if c != "기업명":
            df_pivot[c] = df_pivot[c].astype(int)
    # reset_index()로 문자열 컬럼("기업명")과 정수 컬럼(연도)이 섞이면
    # "DataFrame has column names of mixed type" 경고가 발생하고,
    # 향후 pandas/pyarrow 버전에서 표시 순서가 깨질 위험이 있으므로
    # 컬럼명을 전부 문자열로 통일합니다.
    df_pivot.columns = [str(c) for c in df_pivot.columns]
    st.dataframe(
        df_pivot.style.set_properties(**{"text-align": "center"}),
        width="stretch",
        hide_index=True,
    )
