# app.py
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(layout="wide", page_title="内化追踪原型")

# ========== 阶段2的微模型 ==========
def run_kp001(top_k):
    x_values = [1 + i * (50 - 1) / 19 for i in range(20)]
    y_values = []
    for x in x_values:
        y = 1 - 0.002 * (x - 15) ** 2
        if y < 0:
            y = 0
        y_values.append(y)
    return x_values, y_values

# ========== 阶段4的检测函数 ==========
def detect_conflict(prediction, top_k):
    if prediction == "越大越好" and top_k > 20:
        return True, (
            f"你预测 top_k 越大越好，但当前 top_k={top_k} 时曲线已经在下降。"
            "你之前学的'检索越多信息越全'这个结论，在这里哪里不成立？"
            "试着用'精确率'这个词解释一下。"
        )
    if prediction == "越大越差" and top_k < 10:
        return True, (
            f"你预测 top_k 越大越差，但当前 top_k={top_k} 时曲线还在上升。"
            "试试看：top_k 太小时，回答质量为什么也不好？"
        )
    return False, ""

# ========== 阶段5的连接检测 ==========
def detect_connection(answer_text):
    text = answer_text.lower()
    has_precision = ("精确率" in text) or ("precision" in text) or ("精准率" in text)
    has_decrease = any(w in text for w in ["下降", "降低", "变差", "减少", "掉", "低"])
    return has_precision and has_decrease

# ========== 状态初始化 ==========
if "edge_status" not in st.session_state:
    st.session_state.edge_status = "weak"

# ========== 页面布局 ==========
st.title("内化追踪原型：一条边的生命周期")
col_left, col_right = st.columns([3, 2])

# ---------- 左侧：实验区 ----------
with col_left:
    st.subheader("实验区：检索条数 vs 回答质量")

    prediction = st.selectbox(
        "先预测一下：top_k 增大时，回答质量会怎样？",
        ["越大越好", "越大越差", "先好后差"],
        key="prediction"
    )

    top_k = st.slider("拖动调整 top_k（检索条数）", 1, 50, 10, key="top_k")

    x_vals, y_vals = run_kp001(top_k)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x_vals, y=y_vals, mode="lines",
                             line=dict(color="steelblue", width=2), name="质量曲线"))
    current_y = 1 - 0.002 * (top_k - 15) ** 2
    if current_y < 0:
        current_y = 0
    fig.add_trace(go.Scatter(x=[top_k], y=[current_y], mode="markers",
                             marker=dict(size=14, color="red"), name="当前位置"))
    fig.update_layout(xaxis_title="top_k", yaxis_title="回答质量",
                      yaxis_range=[-0.05, 1.1], height=350,
                      margin=dict(l=40, r=20, t=20, b=40))
    st.plotly_chart(fig, use_container_width=True)

    if st.session_state.edge_status != "stable":
        has_conflict, followup_text = detect_conflict(prediction, top_k)
    else:
        has_conflict, followup_text = False, ""

    if has_conflict:
        if st.session_state.edge_status == "weak":
            st.session_state.edge_status = "fragile"
        st.warning("⚠️ 你的预测和观察结果不一致")
        st.info(followup_text)
        user_answer = st.text_area("你的解释：", key="user_answer")
        if st.button("提交回答"):
            if detect_connection(user_answer):
                st.session_state.edge_status = "stable"
                st.success("✅ 正确！你把两个知识点连接起来了。")
                st.rerun()
            else:
                st.warning("再想想，试着用'精确率'或'precision'这个词。")

    if st.session_state.edge_status == "stable":
        st.success("✅ 这条边已经稳固，你可以重置后再试。")

# ---------- 右侧：图谱 ----------
with col_right:
    st.subheader("知识图谱：边的证据状态")

    status = st.session_state.edge_status
    if status == "weak":
        edge_color, edge_dash, edge_width = "gray", "dash", 1
    elif status == "fragile":
        edge_color, edge_dash, edge_width = "orange", "solid", 3
    else:
        edge_color, edge_dash, edge_width = "green", "solid", 5

    fig_g = go.Figure()
    fig_g.add_trace(go.Scatter(
        x=[0, 1.5], y=[0, 0], mode="lines",
        line=dict(color=edge_color, width=edge_width, dash=edge_dash),
        showlegend=False, hoverinfo="skip"
    ))
    fig_g.add_trace(go.Scatter(
        x=[0], y=[0], mode="markers+text",
        marker=dict(size=80, color="lightblue", line=dict(width=2, color="steelblue")),
        text=["检索条数<br>top_k"], textposition="middle center",
        showlegend=False, hoverinfo="skip"
    ))
    node2_color = "lightgreen" if status == "stable" else "lightgray"
    fig_g.add_trace(go.Scatter(
        x=[1.5], y=[0], mode="markers+text",
        marker=dict(size=80, color=node2_color, line=dict(width=2, color="gray")),
        text=["精确率-召回率<br>权衡"], textposition="middle center",
        showlegend=False, hoverinfo="skip"
    ))
    fig_g.update_layout(
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.5, 2]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.6, 0.6]),
        height=280, margin=dict(l=0, r=0, t=0, b=0)
    )
    st.plotly_chart(fig_g, use_container_width=True)

    if status == "weak":
        st.markdown("**边状态：脆弱（灰色虚线）**")
        st.caption("关系仅存在于教材/预设中，用户尚未验证。")
    elif status == "fragile":
        st.markdown("**边状态：待巩固（橙色实线）**")
        st.caption("用户遇到了反直觉结果，但还没成功用另一个概念解释。")
    else:
        st.markdown("**边状态：稳固（绿色粗线）**")
        st.caption("用户成功调用了另一个知识点来解释当前现象。")

# ---------- 侧边栏 ----------
with st.sidebar:
    st.header("操作说明")
    st.markdown("""
    1. 选一个预测（先想，别急着拖）
    2. 拖滑块，看曲线
    3. 如果预测和观察矛盾，回答追问
    4. 看右侧边的颜色怎么变
    """)
    if st.button("🔄 重置"):
        st.session_state.edge_status = "weak"
        st.rerun()