import os
import sys

# 确保能找到项目模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from graph import build_graph
import history

st.set_page_config(page_title="海报生成 Agent", layout="wide")
st.title("🎨 海报生成 Agent")

tab1, tab2 = st.tabs(["生成新海报", "搜索已做海报"])

# === Tab1：生成 ===
with tab1:
    with st.form("gen_form"):
        user_input = st.text_area(
            "海报需求",
            height=120,
            placeholder="例：萧山头马周三晚 meeting 海报，商务简约风，主标题《领导力的边界》",
        )
        submit = st.form_submit_button("开始生成")

    if submit and user_input:
        progress = st.progress(0, text="启动中...")
        log_box = st.empty()
        app = build_graph()
        try:
            final = app.invoke(
                {"user_input": user_input, "qa_retry_count": 0, "logs": []}
            )
            progress.progress(100, text="完成")
            log_box.code("\n".join(final.get("logs", [])))

            if final.get("final_poster_path") and os.path.exists(
                final["final_poster_path"]
            ):
                st.image(final["final_poster_path"], caption="最终海报", use_column_width=True)
            st.json(final.get("result", {}))
        except Exception as e:
            st.error(f"生成失败：{e}")

# === Tab2：搜索 ===
with tab2:
    kw = st.text_input("关键词搜索（主题/文案/输入）")
    records = history.search(kw)
    st.caption(f"共 {len(records)} 条")
    cols = st.columns(3)
    for i, r in enumerate(records):
        with cols[i % 3]:
            if r.get("final_poster_path") and os.path.exists(r["final_poster_path"]):
                st.image(r["final_poster_path"], use_column_width=True)
            st.caption(r.get("topic") or r.get("user_input", "")[:30])
            with st.expander("详情"):
                st.json(r)