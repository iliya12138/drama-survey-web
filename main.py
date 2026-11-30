# -*- coding: utf-8 -*-
"""
AI漫剧 & 真人短剧 用户观看偏好 交互式分析平台
Streamlit + Pandas + Plotly
运行： streamlit run main.py
"""

import re
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="AI漫剧与真人短剧偏好分析", page_icon="🎬", layout="wide")

PALETTE = px.colors.qualitative.Set2
SKIP_WORDS = {"", "nan", "None", "跳过", "(跳过)", "（跳过）", "未填写"}

# ================= 1. 读数据 =================
@st.cache_data
def load_data():
    for enc in ("utf-8-sig", "gbk", "utf-8"):
        try:
            return pd.read_csv("survey.csv", encoding=enc)
        except Exception:
            continue
    try:
        return pd.read_excel("survey.csv")
    except Exception:
        return pd.read_excel("survey.xlsx")

df = load_data()

# 兼容简表数据集（仅 Q3/Q5/Q7/Q8/Q9 五列时，重命名为可被关键词识别的列名）
SHORT_COLS = {
    "Q3": "3、您的年龄段",
    "Q5": "5、您一般在什么时段观看",
    "Q7": "7、您更偏向哪一类",
    "Q8": "8、您喜欢哪些题材",
    "Q9": "9、您选择时看重哪些因素",
}
if df.shape[1] <= 6 and all(str(c).strip().upper() in SHORT_COLS for c in df.columns):
    df = df.rename(columns={c: SHORT_COLS[str(c).strip().upper()] for c in df.columns})

# ================= 2. 列名定位 =================
def pick(*keywords):
    for c in df.columns:
        if all(k in str(c) for k in keywords):
            return c
    return None

COL = {
    "seen":   pick("是否看过"),
    "role":   pick("身份"),
    "gender": pick("性别"),
    "age":    pick("年龄"),
    "freq":   pick("频率"),
    "period": pick("时段"),
    "dur":    pick("时长"),
    "prefer": pick("偏向"),
    "theme":  pick("题材"),
    "factor": pick("因素"),
    "like_real": pick("完整看完", "真人"),
    "like_ai":   pick("完整看完", "AI"),
    "attr_style": pick("画风"),
    "attr_actor": pick("代入感"),
    "attr_speed": pick("更新更快"),
    "attr_logic": pick("剧情逻辑"),
}

# ================= 3. 文本清洗工具 =================
def norm(v):
    """去空格、去全角空格，用于关键词匹配"""
    return re.sub(r"\s+", "", str(v))

def clean_series(s):
    """去掉跳过/空值"""
    s = s.dropna().astype(str).str.strip()
    return s[~s.isin(SKIP_WORDS)]

def clean_values(s):
    """去跳过 + 归一化，用于分类计数"""
    out = clean_series(s).map(norm)
    return out[out != ""]

def split_multi(s, seps=("┋", "｜", "|", "；", ";", "，", ",")):
    """
    多选题拆分：问卷星真实分隔符是 ┋ / ｜ / ; / ，，
    自动探测当前列实际用的是哪个，避免拆错
    """
    vals = clean_series(s)
    chosen = None
    for sep in seps:
        if vals.str.contains(sep, regex=False).any():
            chosen = sep
            break
    if chosen is None:
        parts = vals
    else:
        parts = vals.str.split(chosen).explode()
    parts = parts.str.strip()
    parts = parts[~parts.isin(SKIP_WORDS)]
    return parts[parts != ""]

def short_label(text):
    """把过长的选项文字缩短，避免饼图标签挤在一起"""
    t = norm(text)
    if "AI" in t and "漫剧" in t:
        return "AI漫剧"
    if "真人" in t and "短剧" in t:
        return "真人短剧"
    if "差不多" in t or "无明显" in t or "没有明显" in t:
        return "无明显偏好"
    return t

LIKERT_ORDER = ["很不满意/很不符合", "不满意/不符合", "一般", "满意/符合", "很满意/很符合"]

def likert_score(v):
    s = norm(v)
    if "很不" in s:
        return 1
    if "很满" in s or "很符" in s:
        return 5
    if "不满" in s or "不符" in s:
        return 2
    if "一般" in s:
        return 3
    if "满意" in s or "符合" in s:
        return 4
    return None

def likert_label(v):
    s = norm(v)
    if "很不" in s:
        return "很不满意"
    if "很满" in s or "很符" in s:
        return "很满意"
    if "不满" in s or "不符" in s:
        return "不满意"
    if "一般" in s:
        return "一般"
    if "满意" in s or "符合" in s:
        return "满意"
    return None

# ================= 4. 侧边栏筛选 =================
st.sidebar.header("🔍 样本筛选")

def msbox(label, col):
    if not col:
        return None
    opts = sorted(clean_series(df[col]).unique())
    return st.sidebar.multiselect(label, opts, default=opts)

f_prefer = msbox("偏好类型", COL["prefer"])
f_age    = msbox("年龄段", COL["age"])
f_gender = msbox("性别", COL["gender"])
f_role   = msbox("身份", COL["role"])

dff = df.copy()
for col, sel in ((COL["prefer"], f_prefer), (COL["age"], f_age),
                 (COL["gender"], f_gender), (COL["role"], f_role)):
    if col and sel:
        dff = dff[clean_series(dff[col]).isin(sel) | dff[col].isna()]

st.sidebar.caption(f"筛选后样本：**{len(dff)} / {len(df)}**")

# ================= 5. 顶部 KPI =================
st.title("🎬 AI漫剧 & 真人短剧 用户观看偏好分析平台")
st.caption("数据来源：问卷星在线问卷（自采数据）　｜　技术栈：Python + Streamlit + Pandas + Plotly")

n = len(dff)
c1, c2, c3, c4 = st.columns(4)
c1.metric("有效样本数", n)

if COL["prefer"]:
    pref_vals = clean_values(dff[COL["prefer"]])
    ai_cnt   = int(pref_vals.str.contains("AI漫剧", regex=False).sum())
    real_cnt = int(pref_vals.str.contains("真人短剧", regex=False).sum())
    c2.metric("AI漫剧偏好人数", ai_cnt, f"{ai_cnt/n*100:.0f}%" if n else "0%")
    c3.metric("真人短剧偏好人数", real_cnt, f"{real_cnt/n*100:.0f}%" if n else "0%")

if COL["freq"]:
    freq_vals = clean_values(dff[COL["freq"]])
    high = int(freq_vals.str.contains("每天|经常|几乎", regex=True).sum())
    c4.metric("高频观看人数", high, f"{high/n*100:.0f}%" if n else "0%")

st.divider()

# ================= 6. 图表工具 =================
def style(fig, h=420):
    fig.update_layout(
        height=h,
        margin=dict(l=10, r=10, t=56, b=10),
        title=dict(font=dict(size=16)),
        font=dict(family="Microsoft YaHei, PingFang SC, sans-serif", size=12),
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(200,200,200,0.3)")
    return fig

def donut(series, title, shorten=True):
    vals = clean_values(series)
    if shorten:
        vals = vals.map(short_label)
    vc = vals.value_counts()
    if vc.empty:
        st.info("该题暂无有效数据")
        return
    fig = px.pie(names=vc.index, values=vc.values, hole=0.45,
                 color_discrete_sequence=PALETTE)
    fig.update_traces(textinfo="percent", textposition="inside", textfont_size=13,
                      hovertemplate="%{label}<br>%{value} 人（%{percent}）<extra></extra>")
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=-0.18,
                                  xanchor="center", x=0.5, font=dict(size=11)))
    style(fig, 430)
    fig.update_layout(title=title)
    st.plotly_chart(fig, use_container_width=True)

def hbar(series, title, topn=12, labels=None):
    vals = clean_values(series) if labels is None else labels
    vc = vals.value_counts().head(topn).sort_values()
    if vc.empty:
        st.info("该题暂无有效数据")
        return
    ldf = pd.DataFrame({"选项": vc.index, "选择人次": vc.values})
    fig = px.bar(ldf, x="选择人次", y="选项", orientation="h",
                 text="选择人次", color_discrete_sequence=[PALETTE[0]])
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>%{x} 人<extra></extra>")
    fig.update_layout(yaxis_title="", xaxis_title="人数", showlegend=False)
    fig.update_xaxes(range=[0, vc.max() * 1.18])
    style(fig, max(360, 34 * len(vc) + 110))
    fig.update_layout(title=title)
    st.plotly_chart(fig, use_container_width=True)

def vbar(series, title, order=None):
    vals = clean_values(series)
    if order:
        vals = vals.map(lambda x: x if x in order else x)
    vc = vals.value_counts()
    if order:
        vc = vc.reindex([o for o in order if o in vc.index])
    if vc.empty:
        st.info("该题暂无有效数据")
        return
    ldf = pd.DataFrame({"选项": vc.index, "人数": vc.values})
    fig = px.bar(ldf, x="选项", y="人数", text="人数",
                 color_discrete_sequence=[PALETTE[1]])
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(xaxis_title="", yaxis_title="人数", showlegend=False)
    fig.update_xaxes(tickangle=-20)
    style(fig, 400)
    fig.update_layout(title=title)
    st.plotly_chart(fig, use_container_width=True)

def show_df(data, height=None):
    """表格展示；本机 pyarrow 异常时自动降级为纯文本表格"""
    try:
        st.dataframe(data, use_container_width=True, hide_index=True, height=height)
    except Exception:
        st.text(data.to_string(index=False))


# ================= 7. 板块切换 =================
MODULES = ["用户画像", "观看习惯", "偏好与题材", "影响因素与认知", "原始数据"]
if "module" not in st.session_state:
    st.session_state.module = MODULES[0]

bcols = st.columns(len(MODULES))
for i, m in enumerate(MODULES):
    if bcols[i].button(m, use_container_width=True,
                       type="primary" if st.session_state.module == m else "secondary"):
        st.session_state.module = m
st.divider()

now = st.session_state.module

# ---------------- 用户画像 ----------------
if now == "用户画像":
    st.subheader("👥 受访者基础画像")
    a, b = st.columns(2)
    with a:
        if COL["gender"]:
            donut(dff[COL["gender"]], "性别构成")
    with b:
        if COL["seen"]:
            donut(dff[COL["seen"]], "真人 / AI漫剧观看经历")
    e, f = st.columns(2)
    with e:
        if COL["age"]:
            vbar(dff[COL["age"]], "年龄段分布")
    with f:
        if COL["role"]:
            hbar(dff[COL["role"]], "受访者身份分布", topn=6)

# ---------------- 观看习惯 ----------------
if now == "观看习惯":
    st.subheader("⏰ 观看频率、时段与单次时长")
    a, b = st.columns(2)
    with a:
        if COL["freq"]:
            vbar(dff[COL["freq"]], "观看频率分布")
    with b:
        if COL["dur"]:
            vbar(dff[COL["dur"]], "单次观看时长分布")

    st.markdown("##### 📺 观看时段（多选题，已按选项拆分统计）")
    if COL["period"]:
        hbar(split_multi(dff[COL["period"]]), "各时段被选择人次", topn=10)

    st.markdown("##### ✅ 完整看完一整部短剧的难易度")
    a2, b2 = st.columns(2)
    with a2:
        if COL["like_real"]:
            vbar(dff[COL["like_real"]].map(likert_label), "「真人短剧」完整看完")
    with b2:
        if COL["like_ai"]:
            vbar(dff[COL["like_ai"]].map(likert_label), "「AI漫剧」完整看完")

# ---------------- 偏好与题材 ----------------
if now == "偏好与题材":
    st.subheader("🎯 真人短剧 / AI漫剧 偏好对比")
    a, b = st.columns([1, 1.4])
    with a:
        if COL["prefer"]:
            donut(dff[COL["prefer"]], "整体偏好构成")
    with b:
        if COL["theme"]:
            hbar(split_multi(dff[COL["theme"]]), "偏好题材排行（多选题拆分）", topn=13)

    if COL["theme"] and COL["prefer"]:
        st.markdown("##### 🧩 不同偏好人群的题材差异")
        tmp = dff[[COL["prefer"], COL["theme"]]].dropna()
        rows = []
        for p, t in zip(tmp[COL["prefer"]], tmp[COL["theme"]]):
            p_norm = short_label(p)
            parts = split_multi(pd.Series([t]))
            for item in parts:
                rows.append({"题材": item, "偏好类型": p_norm})
        cross = pd.DataFrame(rows)
        if not cross.empty:
            top = cross["题材"].value_counts().head(8).index
            cross = cross[cross["题材"].isin(top)]
            cnt = cross.value_counts(["题材", "偏好类型"]).reset_index(name="人数")
            fig = px.bar(cnt, x="题材", y="人数", color="偏好类型", barmode="group",
                         text="人数", color_discrete_sequence=PALETTE)
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(xaxis_title="", yaxis_title="人数",
                              legend_title_text="偏好类型",
                              legend=dict(orientation="h", yanchor="bottom", y=-0.32,
                                          xanchor="center", x=0.5))
            fig.update_xaxes(tickangle=-25)
            style(fig, 460)
            st.plotly_chart(fig, use_container_width=True)

# ---------------- 影响因素与认知 ----------------
if now == "影响因素与认知":
    st.subheader("⚖️ 选择真人短剧 / AI漫剧的影响因素（多选题）")
    if COL["factor"]:
        hbar(split_multi(dff[COL["factor"]]), "各影响因素被选择人次", topn=12)

    st.subheader("💡 对两类短剧的认知评价（1=很不满意，5=很满意）")
    items = [("AI漫剧画风更吸引我", COL["attr_style"]),
             ("真人短剧演员更有代入感", COL["attr_actor"]),
             ("AI漫剧更新更快、选择更多", COL["attr_speed"]),
             ("真人短剧剧情逻辑更稳定", COL["attr_logic"])]
    items = [(t, c) for t, c in items if c]
    if items:
        score_rows, dist_rows = [], []
        for title, col in items:
            sc = dff[col].map(likert_score).dropna()
            if len(sc):
                score_rows.append({"评价项": title, "平均分": round(sc.mean(), 2), "有效人数": len(sc)})
            lab = dff[col].map(likert_label).dropna()
            vc = lab.value_counts()
            for k, v in vc.items():
                dist_rows.append({"评价项": title, "态度": k, "人数": v})

        if score_rows:
            sdf = pd.DataFrame(score_rows)
            a, b = st.columns([1, 1.6])
            with a:
                show_df(sdf)
            with b:
                fig = px.bar(sdf, x="平均分", y="评价项", orientation="h", text="平均分",
                             color_discrete_sequence=[PALETTE[0]], range_x=[0, 5])
                fig.update_traces(textposition="outside", cliponaxis=False)
                fig.update_layout(xaxis_title="平均分（5分制）", yaxis_title="", showlegend=False)
                style(fig, 340)
                st.plotly_chart(fig, use_container_width=True)

        if dist_rows:
            ddf2 = pd.DataFrame(dist_rows)
            order = ["很不满意", "不满意", "一般", "满意", "很满意"]
            fig = px.bar(ddf2, x="人数", y="评价项", color="态度", orientation="h",
                         barmode="stack", category_orders={"态度": order},
                         color_discrete_sequence=PALETTE)
            fig.update_layout(xaxis_title="人数", yaxis_title="",
                              legend_title_text="态度",
                              legend=dict(orientation="h", yanchor="bottom", y=-0.28,
                                          xanchor="center", x=0.5))
            fig.update_yaxes(autorange="reversed")
            style(fig, 420)
            st.plotly_chart(fig, use_container_width=True)

# ---------------- 原始数据 ----------------
if now == "原始数据":
    st.subheader("📄 问卷原始数据（经侧边栏筛选）")
    show_df(dff, height=520)
    st.download_button("⬇️ 导出当前筛选结果 CSV",
                       dff.to_csv(index=False).encode("utf-8-sig"),
                       file_name="filtered_survey.csv", mime="text/csv")
    st.caption(f"当前有效样本 {len(dff)} 条，原始总样本 {len(df)} 条。")

st.divider()
st.caption("© 课程作业 ｜ 图表支持悬浮查看明细、点击图例筛选、框选缩放、右上角导出图片")
