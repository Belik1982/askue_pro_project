import streamlit as st
import pandas as pd
import os
import math
from datetime import datetime
import numpy as np

# Проектные модули
import ui
from ui import t
import parser
import graph_utils
import export_utils
import selection_utils
import ai_utils

# 1. Config
st.set_page_config(page_title="АСКУЭ Pro", layout="wide", page_icon="⚡", initial_sidebar_state="expanded")

# 2. State
if "data_df" not in st.session_state: st.session_state["data_df"] = pd.DataFrame()
if "file_info" not in st.session_state: st.session_state["file_info"] = []
if "messages" not in st.session_state: st.session_state["messages"] = []
if "lang" not in st.session_state: st.session_state["lang"] = "ua"
if "nav_tab" not in st.session_state: st.session_state["nav_tab"] = "tab_graph"
if "is_chat_open" not in st.session_state: st.session_state["is_chat_open"] = False
if "palette_name" not in st.session_state: st.session_state["palette_name"] = "Default"
if "heatmap_palette_name" not in st.session_state: st.session_state["heatmap_palette_name"] = "Default"

defaults = {
    "chart_h": 500, "chart_type": "Line", "line_w": 2, 
    "show_pts": False, "show_anom": False, "legend_pos_val": "top", "bw_mode": False,
    "resample_val": "30T", "theme_mode": "Light", "show_vals": False
}
for k, v in defaults.items():
    if k not in st.session_state: st.session_state[k] = v

# 3. Header
if os.path.exists("logo.png"): st.image("logo.png", width=250)
else: st.title(f"⚡ АСКУЭ Pro")

df = st.session_state["data_df"]

# --- APP LOGIC ---
if df.empty:
    ui.render_sidebar()
    ui.render_start_screen()
    st.markdown("### " + t("source"))
    up = st.file_uploader("Upload .txt (Format 30917)", type=["txt"], accept_multiple_files=True, label_visibility="collapsed")
    
    if up:
        files = [(f.name, f.read()) for f in up]
        with st.spinner("Parsing files..."):
            d, i, errs = parser.parse_askue_files(files, datetime.now().year)
        
        if errs:
            st.error(f"{t('err_parsing')}:")
            for e in errs: st.write(f"- {e}")
            
        if not d.empty:
            st.session_state["data_df"] = d
            st.session_state["file_info"] = i
            st.rerun()

    # Футер на стартовом экране
    ui.render_footer()

# --- MAIN DASHBOARD ---
else:
    # Nav
    tabs_map = {
        "tab_graph": t("tab_graph"), "tab_daily": t("tab_daily"),
        "tab_matrix": t("tab_matrix"), "tab_pq": t("tab_pq"), "tab_table": t("tab_table")
    }
    nav = st.radio("Nav", list(tabs_map.keys()), format_func=lambda x: tabs_map[x], horizontal=True, label_visibility="collapsed")
    st.session_state["nav_tab"] = nav 

    # Filters
    def clear_all_meters(all_m):
        for m in all_m: st.session_state[f"chk_m_{m}"] = False
    def select_all_meters(all_m):
        for m in all_m: st.session_state[f"chk_m_{m}"] = True
    def clear_cons(cons_list):
        for c in cons_list: st.session_state[f"chk_t_{c}"] = False
    def select_cons(cons_list):
        for c in cons_list: st.session_state[f"chk_t_{c}"] = True
    def clear_gen(gen_list):
        for c in gen_list: st.session_state[f"chk_t_{c}"] = False
    def select_gen(gen_list):
        for c in gen_list: st.session_state[f"chk_t_{c}"] = True

    with st.expander(f"🔎 {t('settings')}", expanded=True):
        c1, c2, c3 = st.columns([1.5, 3, 1])
        all_m = sorted(df["MeterID"].unique())
        all_t = sorted(df["Type"].unique())
        d_min, d_max = df["Date"].min(), df["Date"].max()
        
        with c1:
            with st.container(border=True):
                h1, h2, h3 = st.columns([4, 1, 1])
                h1.markdown(f'<span class="filter-header">{t("flt_meters")}</span>', unsafe_allow_html=True)
                if nav == "tab_matrix":
                    sel_m = [st.radio("Meter", all_m, label_visibility="collapsed")]
                else:
                    h2.button("☑️", on_click=select_all_meters, args=(all_m,), key="btn_m_all", help=t("select_all"))
                    h3.button("⬜", on_click=clear_all_meters, args=(all_m,), key="btn_m_clr", help=t("deselect_all"))
                    sel_m = []
                    m_cols = st.columns(3)
                    for idx, m in enumerate(all_m):
                        k = f"chk_m_{m}"; col = m_cols[idx % 3]
                        if k not in st.session_state: st.session_state[k] = True
                        if col.checkbox(m, key=k): sel_m.append(m)
        with c2:
            with st.container(border=True):
                cons_list = [t for t in all_t if "потребление" in t.lower() or "споживання" in t.lower()]
                gen_list = [t for t in all_t if "генерация" in t.lower() or "генерація" in t.lower() or "переток" in t.lower()]
                sel_t = []
                if nav == "tab_matrix":
                    st.markdown(f'<span class="filter-header">{t("mode_cons")} / {t("mode_gen")}</span>', unsafe_allow_html=True)
                    sel_t = [st.radio("Channel", all_t, label_visibility="collapsed")]
                elif nav == "tab_pq":
                    st.markdown(f'<span class="filter-header">{t("mode_cons")}</span>', unsafe_allow_html=True)
                    opt_cons = t("mode_cons").title(); opt_gen = t("mode_gen").title()
                    pq_mode = st.radio("Mode", [opt_cons, opt_gen], label_visibility="collapsed", horizontal=True)
                    if pq_mode == opt_cons: sel_t = cons_list; st.caption(f"Active: {len(cons_list)}")
                    else: sel_t = gen_list; st.caption(f"Active: {len(gen_list)}")
                else:
                    cc1, cc2 = st.columns(2)
                    with cc1:
                        ch1, ch2, ch3 = st.columns([4, 1, 1])
                        ch1.markdown(f'<span class="filter-header">{t("mode_cons")}</span>', unsafe_allow_html=True)
                        ch2.button("☑️", on_click=select_cons, args=(cons_list,), key="btn_c_all", help=t("select_all"))
                        ch3.button("⬜", on_click=clear_cons, args=(cons_list,), key="btn_c_clr", help=t("deselect_all"))
                        for item in cons_list:
                            k = f"chk_t_{item}"
                            if k not in st.session_state: st.session_state[k] = True
                            if st.checkbox(item, key=k): sel_t.append(item)
                    with cc2:
                        gh1, gh2, gh3 = st.columns([4, 1, 1])
                        gh1.markdown(f'<span class="filter-header">{t("mode_gen")}</span>', unsafe_allow_html=True)
                        gh2.button("☑️", on_click=select_gen, args=(gen_list,), key="btn_g_all", help=t("select_all"))
                        gh3.button("⬜", on_click=clear_gen, args=(gen_list,), key="btn_g_clr", help=t("deselect_all"))
                        for item in gen_list:
                            k = f"chk_t_{item}"
                            if k not in st.session_state: st.session_state[k] = False 
                            if st.checkbox(item, key=k): sel_t.append(item)
        with c3:
            with st.container(border=True):
                st.markdown(f'<span class="filter-header">{t("flt_period")}</span>', unsafe_allow_html=True)
                sel_d = st.date_input("D", [d_min, d_max], label_visibility="collapsed")

    # Apply Filters
    mask = (df["MeterID"].isin(sel_m)) & (df["Type"].isin(sel_t))
    if len(sel_d) == 2: mask &= (df["Date"] >= sel_d[0]) & (df["Date"] <= sel_d[1])
    df_v = df[mask].copy()
    
    if not df_v.empty:
        grouped = df_v.groupby(["MeterID", "Type"])["Value"]
        df_v["mean"] = grouped.transform("mean"); df_v["std"] = grouped.transform("std")
        df_v["z_score"] = (df_v["Value"] - df_v["mean"]) / df_v["std"].replace(0, 1)
        df_v["is_anomaly"] = df_v["z_score"].abs() > 3.0

    ui.render_sidebar(df_context=df_v, file_info=st.session_state.get("file_info", []))

    if df_v.empty:
        st.warning(t("no_data"))
    else:
        # --- KPI ---
        cons_act = df_v[df_v["Suffix"] == 2]["Value"].sum(); cons_react = df_v[df_v["Suffix"] == 4]["Value"].sum()
        peak_val = df_v[df_v["Suffix"] == 2]["Value"].max(); 
        if pd.isna(peak_val): peak_val = 0
        cos_phi = cons_act / math.sqrt(cons_act**2 + cons_react**2) if cons_act > 0 else 0
        gen_act = df_v[df_v["Suffix"] == 1]["Value"].sum(); gen_react = df_v[df_v["Suffix"] == 3]["Value"].sum()
        tm = st.session_state["theme_mode"]

        with st.container(border=True):
            k1, k2, k3, k4, k5, k6 = st.columns(6)
            with k1:
                st.caption(f"{t('kpi_act_name')} ({t('kpi_act_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{cons_act:,.0f}".replace(",", " "), t('kpi_cons_label'), tm, True), unsafe_allow_html=True)
            with k2:
                st.caption(f"{t('kpi_react_name')} ({t('kpi_react_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{cons_react:,.0f}".replace(",", " "), t('kpi_cons_label'), tm, True), unsafe_allow_html=True)
            with k3:
                st.caption(f"{t('kpi_act_name')} ({t('kpi_act_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{gen_act:,.0f}".replace(",", " "), t('kpi_gen_label'), tm, False), unsafe_allow_html=True)
            with k4:
                st.caption(f"{t('kpi_react_name')} ({t('kpi_react_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{gen_react:,.0f}".replace(",", " "), t('kpi_gen_label'), tm, False), unsafe_allow_html=True)
            k5.metric(t("kpi_cos"), f"{cos_phi:.3f}")
            k6.metric(f"{t('kpi_peak')} ({t('kpi_peak_suffix')})", f"{peak_val:,.0f}".replace(",", " "))

        # --- GRAPHS ---
        h = st.session_state["chart_h"]; w = st.session_state["line_w"]
        l_pos = st.session_state.get("legend_pos_val", "top")
        bw = st.session_state.get("bw_mode", False)
        pl_template = "plotly_dark" if st.session_state.get("theme_mode") == "Dark" else "plotly_white"
        ap = df_v["Suffix"].isin([1, 2]).any(); rp = df_v["Suffix"].isin([3, 4]).any()
        units = " (кВт)" if ap and not rp else " (кВАр)" if rp and not ap else " (кВт / кВАр)"
        common_labels = {"x": t("ax_date"), "y": t("ax_value") + units, "bw": bw}
        
        # Получаем выбранную палитру
        current_palette = st.session_state.get("palette_name", "Default")

        if nav == "tab_graph":
            st.caption(t("desc_30m"))
            res = st.session_state.get("resample_val", "30T")
            pts_count = len(df_v); unique_s = len(df_v[["MeterID", "Type"]].drop_duplicates())
            if res == "30T" and (pts_count / (unique_s or 1)) > 4000:
                st.toast(t("msg_auto_downsample"), icon="⚠️")
                plot_df = df_v.set_index("DateTime").groupby(["MeterID", "Type"])["Value"].resample("2H").mean().reset_index(); anom = False
            elif res != "30T":
                plot_df = df_v.set_index("DateTime").groupby(["MeterID", "Type"])["Value"].resample(res).mean().reset_index(); anom = False
            else: plot_df = df_v; anom = st.session_state["show_anom"]

            fig = graph_utils.plot_30min_graph(
                plot_df, h, w, st.session_state["show_pts"], anom, 
                st.session_state["chart_type"], l_pos, bw, common_labels, pl_template,
                palette_name=current_palette
            )
            ev = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="box")
            
            sel_range = None
            if ev and ev.get("selection") and ev["selection"].get("box"):
                xs = ev["selection"]["box"][0].get("x", []);
                if xs: sel_range = [pd.to_datetime(xs[0]), pd.to_datetime(xs[1])]
            
            if sel_range:
                stats, tr = selection_utils.compute_detailed_selection_stats(df_v, sel_range)
                if stats: st.markdown(ui.generate_detailed_stats_html(stats, tr), unsafe_allow_html=True)

        elif nav == "tab_daily": 
            st.caption(t("desc_daily"))
            fig = graph_utils.plot_daily_bar(df_v, h, l_pos, common_labels, pl_template, palette_name=current_palette)
            st.plotly_chart(fig, use_container_width=True)

        elif nav == "tab_matrix": 
            st.caption(t("desc_matrix"))
            # Используем специфическую палитру для матрицы
            matrix_palette = st.session_state.get("heatmap_palette_name", "Default")
            fig = graph_utils.plot_heatmap(df_v, h, st.session_state.get("show_vals", False), common_labels, pl_template, palette_name=matrix_palette)
            st.plotly_chart(fig, use_container_width=True)

        elif nav == "tab_pq": 
            st.caption(t("desc_pq"))
            pq_lbl = {"p": t("ax_p") + " (кВт)", "q": t("ax_q") + " (кВАр)", "bw": bw}
            fig = graph_utils.plot_pq_scatter(df_v, h, True, l_pos, bw, pq_lbl, pl_template, palette_name=current_palette)
            st.plotly_chart(fig, use_container_width=True)
        
        elif nav == "tab_table":
            st.caption(t("desc_table"))
            cols_to_show = ["DateTime", "MeterID", "Type", "Value"]
            table_df = df_v[cols_to_show].copy()
            
            if st.session_state["lang"] == "ua":
                rename_map = {"DateTime": "Дата і час", "MeterID": "Лічильник", "Type": "Канал", "Value": "Значення"}
            else:
                rename_map = {"DateTime": "Дата и время", "MeterID": "Счетчик", "Type": "Канал", "Value": "Значение"}
            
            table_df.rename(columns=rename_map, inplace=True)
            sort_col = list(rename_map.values())[0]
            
            # Настройка формата столбца значений
            val_col = list(rename_map.values())[3]
            st.dataframe(
                table_df.sort_values(sort_col), 
                use_container_width=True, 
                height=600,
                column_config={
                    val_col: st.column_config.NumberColumn(val_col, format="%.2f")
                }
            )
            
            c1, c2 = st.columns(2)
            c1.download_button("Excel", export_utils.export_excel_bytes(df_v), "data.xlsx")
            c2.download_button("PDF", export_utils.export_pdf_summary(df_v, st.session_state["file_info"]), "report.pdf")

    # --- FOOTER ---
    ui.render_footer()

    # --- FLOATING CHAT ---
    ui.render_chat_html_js()
    fab_container = st.container()
    with fab_container:
        st.markdown('<div id="chat-fab-container"></div>', unsafe_allow_html=True)
        if st.button(t("chat_open_btn"), key="fab_chat_toggle"):
            st.session_state.is_chat_open = not st.session_state.is_chat_open
            st.rerun()

    if st.session_state.is_chat_open:
        chat_content_container = st.container()
        with chat_content_container:
            st.markdown('<div id="streamlit-chat-content"></div>', unsafe_allow_html=True)
            with st.expander(t("ai_sets")):
                api_key = st.secrets.get("GOOGLE_API_KEY")
                if not api_key: st.error(t("ai_key_err"))
                st.session_state["model_name"] = st.selectbox("Model", ["gemini-2.5-pro", "gemini-2.5-flash"])
                data_for_ai = df_v if 'df_v' in locals() and not df_v.empty else df
                if data_for_ai.empty: st.warning("Загрузите данные")
                elif st.button(t("ai_load_btn"), use_container_width=True):
                    from ai_utils import prepare_ai_system_prompt
                    sys, _ = prepare_ai_system_prompt(data_for_ai, st.session_state.get("file_info", []), st.session_state["lang"])
                    st.session_state["sys_prompt_text"] = sys
                    st.session_state["messages"] = [{"role": "model", "content": t("ai_ready")}]
            
            messages_container = st.container(height=300)
            for msg in st.session_state.get("messages", []):
                messages_container.chat_message(msg["role"]).write(msg["content"])
            
            if prompt := st.chat_input(t("ai_q_placeholder")):
                api_key = st.secrets.get("GOOGLE_API_KEY")
                if not api_key: st.error(t("ai_key_err"))
                else:
                    st.session_state["messages"].append({"role": "user", "content": prompt})
                    with st.spinner(t("ai_analyzing")):
                        from ai_utils import ai_generate_reply
                        history = [{"role": "user", "content": st.session_state.get("sys_prompt_text","")}] + st.session_state.get("messages", [])
                        response = ai_generate_reply(api_key, st.session_state["model_name"], history)
                        st.session_state["messages"].append({"role": "assistant", "content": response})
                        st.rerun()