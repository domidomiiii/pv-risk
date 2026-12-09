"""PV-Risk 主入口。运行：python app.py 或 streamlit run app.py"""
from __future__ import annotations

import os
import sys

# 保证以任意工作目录启动都能导入项目内包
_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

# python app.py 直接运行时转调 streamlit run；已在 streamlit 内则跳过
if __name__ == "__main__":
    from streamlit.runtime.scriptrunner import get_script_run_ctx

    if get_script_run_ctx() is None:
        import subprocess

        sys.exit(subprocess.call(
            [sys.executable, "-m", "streamlit", "run", os.path.abspath(__file__)]
            + sys.argv[1:]
        ))

import streamlit as st

from components.sidebar import render_sidebar
from components.theme import inject_css
from database.db import init_db
from views import company_assessment, dashboard, data_management, empirical_analysis

# 页面配置
st.set_page_config(
    page_title="PV-Risk · 光伏上市公司财务风险预警系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 数据库初始化 → 首屏 CTA 跳转（URL query）→ 侧栏（含动效开关）→ 注入全局样式
init_db()
nav = st.query_params.get("nav")
if nav in ("dashboard", "assessment", "empirical", "data"):
    st.session_state["pv_nav"] = nav
    st.query_params.clear()
selection = render_sidebar()
inject_css(motion=st.session_state.get("pv_motion", True))

if selection == "dashboard":
    dashboard.render()
elif selection == "assessment":
    company_assessment.render()
elif selection == "empirical":
    empirical_analysis.render()
elif selection == "data":
    data_management.render()
