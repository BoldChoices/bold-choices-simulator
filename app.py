"""
选择生猛 · 终身收入9路径模拟器 v4.1
==============================
修复: 椭圆手柄 / ❓显示 / 动态彩色徽章
"""

import streamlit as st
import plotly.graph_objects as go
from calculator import (
    STAGES, STAGE_SPREADS, DEFAULT_NEUTRAL_GROWTH, DEFAULT_PREMIUMS,
    PATHS, calc_all_paths, get_key_findings, CAREER_YEARS,
)


# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="选择生猛 · 终身收入9路径模拟器",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 区间判定（核心新增逻辑）
# ============================================================
def get_zone(value):
    """根据数值返回区间信息：(区间名, 颜色, emoji)"""
    if value < 0:
        return ("衰退区", "#DC2626", "📉")
    elif value <= 8:
        return ("平稳区", "#F59E0B", "⚖️")
    else:
        return ("增长区", "#16A34A", "📈")


# ============================================================
# 自定义 CSS（v4.1 强化版）
# ============================================================
st.markdown("""
<style>
html, body, [class*="css"], .stMarkdown {
    font-family: "PingFang SC", "Microsoft YaHei", -apple-system, sans-serif !important;
}

[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

/* ========== 主标题 ========== */
.main-title {
    background: linear-gradient(90deg, #F59E0B, #FBBF24, #F59E0B);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.6rem; font-weight: 800;
    text-align: center; margin: 0;
    letter-spacing: 1px;
}
.sub-title {
    text-align: center; color: #9CA3AF;
    font-size: 1.05rem;
    margin: 8px 0 32px 0; font-weight: 300;
}

/* ========== 侧边栏 ========== */
.sidebar-section-title {
    font-size: 1.0rem; font-weight: 700;
    color: #F5C97A;
    padding: 10px 0 6px 0;
    border-bottom: 1px solid rgba(245, 201, 122, 0.2);
    margin: 20px 0 12px 0;
}

.legend-card {
    background: linear-gradient(135deg, rgba(217,119,6,0.08), rgba(245,158,11,0.04));
    border: 1px solid rgba(245, 201, 122, 0.2);
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 16px;
    font-size: 0.85rem; color: #D1D5DB; line-height: 1.7;
}
.legend-card .legend-title {
    color: #F5C97A; font-weight: 600;
    font-size: 0.88rem; margin-bottom: 4px;
}

/* ========== 动态徽章（核心新增）========== */
.zone-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 12px;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 6px 0 -8px 0;
    letter-spacing: 0.5px;
}

/* ========== 滑块通用强化（提升 CSS 优先级）========== */
section[data-testid="stSidebar"] div[data-baseweb="slider"] {
    margin-top: 2px;
}

/* 椭圆 Pill 手柄 - 用更高优先级选择器覆盖默认样式 */
section[data-testid="stSidebar"] div[data-baseweb="slider"] div[role="slider"] {
    width: 28px !important;
    height: 14px !important;
    border-radius: 8px !important;
    background: #FFFFFF !important;
    border: none !important;
    transition: all 0.2s ease !important;
}

section[data-testid="stSidebar"] div[data-baseweb="slider"] div[role="slider"]:hover {
    transform: scale(1.1);
}

/* ========== 阶段涨薪率：三色渐变轨道 + 橙边椭圆 ========== */
.stage-zone div[data-baseweb="slider"] div[role="slider"] {
    box-shadow: 0 0 0 2px #D97706, 0 2px 10px rgba(217,119,6,0.6) !important;
}
.stage-zone div[data-baseweb="slider"] > div > div:first-child {
    background: linear-gradient(90deg,
        #DC2626 0%, #DC2626 50%,
        #FBBF24 50%, #FBBF24 63.33%,
        #16A34A 63.33%, #16A34A 100%
    ) !important;
    height: 6px !important;
    border-radius: 3px !important;
    opacity: 0.85;
}

/* ========== 溢价参数：紫色 ========== */
.premium-zone div[data-baseweb="slider"] div[role="slider"] {
    box-shadow: 0 0 0 2px #8B5CF6, 0 2px 10px rgba(139,92,246,0.6) !important;
}
.premium-zone div[data-baseweb="slider"] > div > div:first-child {
    background: linear-gradient(90deg, #4C1D95, #8B5CF6, #C4B5FD) !important;
    height: 6px !important;
    border-radius: 3px !important;
}

/* ========== 折现率：蓝色 ========== */
.discount-zone div[data-baseweb="slider"] div[role="slider"] {
    box-shadow: 0 0 0 2px #3B82F6, 0 2px 10px rgba(59,130,246,0.6) !important;
}
.discount-zone div[data-baseweb="slider"] > div > div:first-child {
    background: linear-gradient(90deg, #1E3A8A, #3B82F6, #93C5FD) !important;
    height: 6px !important;
    border-radius: 3px !important;
}

/* 隐藏滑块自带的当前值显示（避免与徽章重复） */
.stage-zone div[data-baseweb="slider"] [data-testid="stTickBar"] > div:nth-child(2) {
    display: none !important;
}

/* 滑块的端点数字（min/max） */
section[data-testid="stSidebar"] div[data-baseweb="slider"] [data-testid="stTickBar"] {
    color: #6B7280 !important;
    font-size: 0.72rem !important;
}

/* 滑块 label */
section[data-testid="stSidebar"] .stSlider label {
    color: #E5E7EB !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
}

/* ========== 关键发现卡片 ========== */
.finding-card {
    background: linear-gradient(135deg, rgba(217,119,6,0.12), rgba(245,158,11,0.04));
    border: 1px solid rgba(245, 201, 122, 0.25);
    border-radius: 14px;
    padding: 20px 22px; margin: 6px 0;
    transition: all 0.3s ease;
}
.finding-card:hover {
    border-color: rgba(245, 201, 122, 0.5);
    transform: translateY(-2px);
}
.finding-label { font-size: 0.88rem; color: #9CA3AF; line-height: 1.5; }
.finding-value {
    font-size: 2.1rem; font-weight: 800;
    margin: 8px 0; letter-spacing: -0.5px;
}
.finding-sub { font-size: 0.78rem; color: #6B7280; margin-top: 4px; }

/* ========== Slogan ========== */
.slogan-block {
    margin: 60px auto 20px auto; text-align: center;
    padding: 32px 20px;
    border-top: 1px solid rgba(245, 201, 122, 0.15);
    border-bottom: 1px solid rgba(245, 201, 122, 0.15);
    max-width: 800px;
}
.slogan-text {
    font-size: 1.4rem; font-weight: 300;
    color: #F5C97A; letter-spacing: 4px;
    line-height: 1.8;
}
.slogan-brand {
    font-size: 1.1rem; color: #D97706;
    font-weight: 600; letter-spacing: 2px; margin-top: 12px;
}

.data-source {
    color: #6B7280; font-size: 0.78rem;
    text-align: center; margin: 20px 0; line-height: 1.6;
}

.findings-title {
    font-size: 1.4rem; font-weight: 700;
    color: #F5C97A; margin: 32px 0 16px 0;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 主标题
# ============================================================
st.markdown('<div className="main-title">🎯 选择生猛 · 终身收入9路径模拟器</div>', unsafe_allow_html=True)
st.markdown('<div className="sub-title">拖动滑块 · 图表实时响应 · 看选择如何决定终身收入</div>', unsafe_allow_html=True)


# ============================================================
# 侧边栏
# ============================================================
with st.sidebar:
    st.markdown("## 🎚️ 参数控制台")

    # 图例
    st.markdown("""
    <div className="legend-card">
        <div className="legend-title">📊 滑块色区 · 宏观经济预期</div>
        📉 衰退区 &nbsp;·&nbsp; ⚖️ 平稳区 &nbsp;·&nbsp; 📈 增长区
        <div className="legend-title" style="margin-top:10px">🎭 柱状图分档 · 3种人生选择</div>
        🟢 乐观 &nbsp;·&nbsp; 🟡 中性 &nbsp;·&nbsp; 🔴 保守
    </div>
    """, unsafe_allow_html=True)

    # ---- 折现率 ----
    st.markdown('<div className="sidebar-section-title">⚙️ 全局参数</div>', unsafe_allow_html=True)
    st.markdown('<div className="discount-zone">', unsafe_allow_html=True)
    discount_rate = st.slider(
        "折现率（未来的钱，在今天值多少）",
        min_value=0.0, max_value=12.0,
        value=0.0, step=0.5, format="%.1f%%",
        help="0% = 不折现，简单累加 ｜ 数值越大，未来收入折算到今天越少"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ---- 阶段涨薪率 ----
    st.markdown(
        '<div className="sidebar-section-title">📈 阶段涨薪率（中性档基准）</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div className="stage-zone">', unsafe_allow_html=True)

    neutral_growth = {}
    for stage in STAGES:
        name = stage["name"]
        spread = STAGE_SPREADS[name]

        # ❓ 注释内容
        help_text = (
            f"📌 {name} · {stage['label']}\n\n"
            f"滑块设定的是「中性人生」的涨薪率。\n\n"
            f"🟢 乐观人生 = 中性 + {spread['optimistic']}%\n"
            f"🟡 中性人生 = 滑块当前值\n"
            f"🔴 保守人生 = 中性 − {spread['conservative']}%\n\n"
            f"数据规律源自薪智 2025 系列报告。"
        )

        # 滑块（label 显示，问号自动出现）
        neutral_growth[name] = st.slider(
            label=f"{name} · {stage['label']}",
            min_value=-30.0, max_value=30.0,
            value=DEFAULT_NEUTRAL_GROWTH[name],
            step=0.5, format="%.1f%%",
            key=f"growth_{name}",
            help=help_text,
        )

        # 动态彩色徽章（核心新增）
        zone_name, zone_color, zone_emoji = get_zone(neutral_growth[name])
        st.markdown(f"""
        <div style="margin: -10px 0 12px 0;">
            <span className="zone-badge" style="
                background: {zone_color}22;
                color: {zone_color};
                border: 1px solid {zone_color}66;
            ">{zone_emoji} {zone_name} · {neutral_growth[name]:+.1f}%</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ---- 溢价参数 ----
    st.markdown(
        '<div className="sidebar-section-title">💎 溢价参数（特殊加成）</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div className="premium-zone">', unsafe_allow_html=True)

    premiums = {
        "ai": st.slider(
            "AI 技能溢价", 0.0, 50.0, DEFAULT_PREMIUMS["ai"], 1.0, format="%.0f%%",
            help="具备 AI 实操能力的人才薪资增幅\n\n来源：普华永道·2024 全球AI就业动态调查"
        ),
        "comp": st.slider(
            "复合型人才溢价", 0.0, 50.0, DEFAULT_PREMIUMS["comp"], 1.0, format="%.0f%%",
            help="「行业+AI/数字化」等跨域叠加溢价\n\n来源：薪智·2025 物业管理行业薪酬报告"
        ),
        "school": st.slider(
            "重点院校溢价", 0.0, 50.0, DEFAULT_PREMIUMS["school"], 1.0, format="%.0f%%",
            help="同行业同学历，重点院校的起薪溢价\n\n来源：易路&薪智·2025 毕业生报告"
        ),
        "jump": st.slider(
            "跳槽溢价（第5年）", 0.0, 50.0, DEFAULT_PREMIUMS["jump"], 1.0, format="%.0f%%",
            help="第 5 年发生一次跳槽带来的薪资跃升\n\n来源：任仕达·2025 科技与数字化薪酬指南"
        ),
    }
    st.markdown('</div>', unsafe_allow_html=True)


# ============================================================
# 计算 + 柱状图
# ============================================================
results = calc_all_paths(neutral_growth, premiums, discount_rate)
findings = get_key_findings(results)

labels = [r["short_name"] for r in results]
values = [r["total"] for r in results]
colors = [r["color"] for r in results]

fig = go.Figure()
fig.add_trace(go.Bar(
    x=labels, y=values,
    marker=dict(color=colors, line=dict(color="rgba(255,255,255,0.15)", width=1)),
    text=[f"{v:.0f}" for v in values],
    textposition="outside",
    textfont=dict(size=14, family="PingFang SC", color="#E5E7EB"),
    hovertemplate="<b>%{x}</b><br />40 年总收入：<b>%{y:.1f} 万元</b><extra></extra>",
    width=0.62,
))

group_annotations = [
    dict(x=1, y=-0.22, xref="x", yref="paper",
         text='<b style="color:#5B9BD5; font-size:17px">🔮 蓝图画手</b>',
         showarrow=False),
    dict(x=4, y=-0.22, xref="x", yref="paper",
         text='<b style="color:#ED7D31; font-size:17px">⚡ 蓄能工匠</b>',
         showarrow=False),
    dict(x=7, y=-0.22, xref="x", yref="paper",
         text='<b style="color:#70AD47; font-size:17px">🔧 营造师傅</b>',
         showarrow=False),
]

group_shapes = [
    dict(type="line", xref="x", yref="paper",
         x0=2.5, x1=2.5, y0=0, y1=1,
         line=dict(color="rgba(255,255,255,0.1)", width=1, dash="dash")),
    dict(type="line", xref="x", yref="paper",
         x0=5.5, x1=5.5, y0=0, y1=1,
         line=dict(color="rgba(255,255,255,0.1)", width=1, dash="dash")),
]

fig.update_layout(
    height=560,
    margin=dict(l=70, r=20, t=20, b=120),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family="PingFang SC", size=12, color="#E5E7EB"),
    yaxis=dict(
        title=dict(text="40 年总收入（万元）",
                   font=dict(size=14, family="PingFang SC", color="#9CA3AF")),
        gridcolor="rgba(255,255,255,0.06)",
        zerolinecolor="rgba(255,255,255,0.15)",
        tickfont=dict(color="#9CA3AF"),
    ),
    xaxis=dict(showgrid=False, tickfont=dict(size=11, color="#D1D5DB")),
    showlegend=False,
    annotations=group_annotations,
    shapes=group_shapes,
    transition=dict(duration=400, easing="cubic-in-out"),
)

st.plotly_chart(fig, use_container_width=True)


# ============================================================
# 关键发现 3 张卡
# ============================================================
st.markdown('<div className="findings-title">📊 关键发现（实时计算）</div>', unsafe_allow_html=True)

cols = st.columns(3)

gap = findings["charger_gap"]
gap_color = "#16A34A" if gap > 0 else "#DC2626"
cols[0].markdown(f"""
<div className="finding-card">
    <div className="finding-label">⚡ 同一种路径，天花板 vs 地板</div>
    <div className="finding-value" style="color:{gap_color}">{gap:+.0f} <span style="font-size:1.2rem">万</span></div>
    <div className="finding-sub">蓄能工匠·乐观 − 蓄能工匠·保守 ｜ 同样的资质，选对路 vs 选错路</div>
</div>
""", unsafe_allow_html=True)

vs = findings["maker_vs_decoder"]
vs_color = "#16A34A" if vs > 0 else "#DC2626"
cols[1].markdown(f"""
<div className="finding-card">
    <div className="finding-label">🔧 下功夫的师傅，能赢躺平的高分画手吗？</div>
    <div className="finding-value" style="color:{vs_color}">{vs:+.0f} <span style="font-size:1.2rem">万</span></div>
    <div className="finding-sub">营造师傅·乐观 − 蓝图画手·保守 ｜ 正数 = 师傅赢，证明「选择 &gt; 分数」</div>
</div>
""", unsafe_allow_html=True)

ratio = findings["max_min_ratio"]
diff = findings["max_min_diff"]
cols[2].markdown(f"""
<div className="finding-card">
    <div className="finding-label">🌍 最高 vs 最低，差多少倍？</div>
    <div className="finding-value" style="color:#D97706">{ratio:.1f} <span style="font-size:1.2rem">倍</span></div>
    <div className="finding-sub">差值 {diff:.0f} 万 ｜ 同样 40 年，最赚 vs 最少的倍数差</div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 操作说明
# ============================================================
with st.expander("📖 如何使用 · 点击展开"):
    st.markdown("""
    1. **拖动「阶段涨薪率」滑块** — 滑到红区 📉 = 衰退预期，黄区 ⚖️ = 平稳，绿区 📈 = 高增长
    2. **拖动「溢价参数」滑块** — 调整 AI / 复合 / 院校 / 跳槽的加成幅度
    3. **观察柱状图与关键发现卡片** — 看 9 条人生路径如何随你的假设而变化

    💡 鼠标悬停在每个滑块标题旁的 ❓ 图标上，可以看到该阶段乐观/保守的派生规则。
    """)


# ============================================================
# Slogan + 数据来源
# ============================================================
st.markdown("""
<div className="slogan-block">
    <div className="slogan-text">每段生猛的人生，都始于一次选择</div>
    <div className="slogan-brand">—— 选择生猛 ——</div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div className="data-source">
    💡 数据来源：薪智·2025 系列报告 ｜ 易路&薪智·2025 高校毕业生就业现状与薪酬趋势分析报告 ｜ 嘉驰国际·2025 行业薪酬白皮书 ｜ 普华永道·2024 全球 AI 就业动态调查 ｜ 世界经济论坛·2025 未来就业报告
</div>
""", unsafe_allow_html=True)