import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# --- 页面配置 ---
st.set_page_config(page_title="智能健身数据看板", layout="wide")
st.title("🏋️ 智能健身：教练端 & 学员数据面板")

# --- 模拟数据库 (实际应用可连接 Airtable 或 Google Sheets) ---
if 'db' not in st.session_state:
    st.session_state.db = pd.DataFrame(columns=['日期', '姓名', '训练情况', '静息心率', '消耗大卡'])

# --- 侧边栏：工作流 1 - 数据录入 ---
with st.sidebar:
    st.header("📥 数据录入 (工作流 1)")
    with st.form("input_form"):
        name = st.text_input("学员姓名")
        training = st.selectbox("训练情况", ["腿部大重量", "胸背肥大", "高强度有氧", "核心/恢复", "休息日"])
        rhr = st.number_input("静息心率 (RHR)", min_value=40, max_value=120, value=65)
        calories = st.number_input("消耗大卡", min_value=0, max_value=2000, value=500)
        submit = st.form_submit_button("记录并生成报告")
        
        if submit and name:
            new_data = {
                '日期': datetime.now().strftime("%Y-%m-%d"),
                '姓名': name,
                '训练情况': training,
                '静息心率': rhr,
                '消耗大卡': calories
            }
            st.session_state.db = pd.concat([st.session_state.db, pd.DataFrame([new_data])], ignore_index=True)
            st.success(f"✅ {name} 的数据已存档")

# --- 主界面：数据展示与统计 ---
tab1, tab2 = st.tabs(["📊 今日报告与对比", "📈 周期统计复盘 (工作流 2)"])

with tab1:
    if not st.session_state.db.empty:
        # 学员对比图表
        st.subheader("🔥 学员消耗对比榜")
        fig = px.bar(st.session_state.db, x='姓名', y='消耗大卡', color='姓名', title="今日消耗排行")
        st.plotly_chart(fig, use_container_width=True)

        # 最新一条记录的营养建议
        latest = st.session_state.db.iloc[-1]
        st.divider()
        st.subheader(f"🍏 {latest['姓名']} 的通俗营养建议")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("今日消耗", f"{latest['消耗大卡']} kcal")
            st.metric("静息心率", f"{latest['静息心率']} bpm")
        
        with col2:
            st.info(f"**教练点评：** 今天的【{latest['训练情况']}】属于高耗能训练。")
            st.warning("**营养比喻：** 就像手机跑了个大型游戏电量见底，你现在需要的是‘原装快充’（优质碳水+蛋白），而不是随便插个‘慢速充电线’（只吃蔬菜）。")
            st.write("**生理原理：** 此时身体处于‘窗口期’，胰岛素敏感度极高，补充碳水能最快速度抑制皮质醇，保护你的肌肉不被‘拆东墙补西墙’。")
    else:
        st.info("等待数据输入中...")

with tab2:
    search_name = st.text_input("输入学员姓名进行 /统计")
    if search_name:
        user_data = st.session_state.db[st.session_state.db['姓名'] == search_name]
        if not user_data.empty:
            st.subheader(f"📈 {search_name} 的周期分析报告")
            st.line_chart(user_data.set_index('日期')['静息心率'])
            
            avg_rhr = user_data['静息心率'].mean()
            if user_data['静息心率'].iloc[-1] > avg_rhr + 5:
                st.error("🚨 预警：静息心率显著升高，提示中枢神经系统疲劳，建议下节课降低 20% 负荷。")
            else:
                st.success("✅ 恢复良好，状态稳定，可以尝试突破重量。")
        else:
            st.error("未找到该学员数据。")
