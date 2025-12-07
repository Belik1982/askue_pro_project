import streamlit as st
import pandas as pd
import os
import math
import streamlit.components.v1 as components
from datetime import datetime
import numpy as np

import ui
from ui import t
import parser
import graph_utils
import export_utils
import selection_utils
import ai_utils

# 1. Config
st.set_page_config(page_title="АСКУЭ Pro", layout="wide", page_icon="⚡", initial_sidebar_state="expanded")

# 2. State initialization
if "data_df" not in st.session_state: st.session_state["data_df"] = pd.DataFrame()
if "file_info" not in st.session_state: st.session_state["file_info"] = []
if "messages" not in st.session_state: st.session_state["messages"] = []
if "lang" not in st.session_state: st.session_state["lang"] = "ua"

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

# --- DATA LOADING SCREEN ---
if df.empty:
    ui.render_sidebar("tab_graph") 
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
    # --- NAV ---
    tabs_map = {
        "tab_graph": t("tab_graph"), "tab_daily": t("tab_daily"),
        "tab_matrix": t("tab_matrix"), "tab_pq": t("tab_pq"), "tab_table": t("tab_table")
    }
    nav = st.radio("Nav", list(tabs_map.keys()), format_func=lambda x: tabs_map[x], horizontal=True, label_visibility="collapsed")
    
    # --- FILTERS ---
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
        
        # 1. METERS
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
                        col_idx = idx % 3
                        k = f"chk_m_{m}"
                        if k not in st.session_state: st.session_state[k] = True
                        if m_cols[col_idx].checkbox(m, key=k):
                            sel_m.append(m)

        # 2. CHANNELS
        with c2:
            with st.container(border=True):
                col_cons, col_gen = st.columns(2)
                
                cons_list = [t for t in all_t if "потребление" in t.lower() or "споживання" in t.lower()]
                gen_list = [t for t in all_t if "генерация" in t.lower() or "генерація" in t.lower() or "переток" in t.lower()]
                
                sel_t = []

                if nav == "tab_matrix":
                    with col_cons:
                        st.markdown(f'<span class="filter-header">{t("mode_cons")} / {t("mode_gen")}</span>', unsafe_allow_html=True)
                        sel_t = [st.radio("Channel", all_t, label_visibility="collapsed")]
                        
                elif nav == "tab_pq":
                    with col_cons:
                        st.markdown(f'<span class="filter-header">{t("mode_cons")}</span>', unsafe_allow_html=True)
                        # ЛОКАЛИЗОВАННЫЕ ОПЦИИ
                        opt_cons = t("mode_cons").title()
                        opt_gen = t("mode_gen").title()
                        
                        pq_mode = st.radio("Mode", [opt_cons, opt_gen], label_visibility="collapsed", horizontal=True)
                        
                        if pq_mode == opt_cons:
                            sel_t = cons_list
                            st.caption(f"Active: {len(cons_list)}")
                        else:
                            sel_t = gen_list
                            st.caption(f"Active: {len(gen_list)}")
                
                else:
                    with col_cons:
                        ch1, ch2, ch3 = st.columns([4, 1, 1])
                        ch1.markdown(f'<span class="filter-header">{t("mode_cons")}</span>', unsafe_allow_html=True)
                        ch2.button("☑️", on_click=select_cons, args=(cons_list,), key="btn_c_all", help=t("select_all"))
                        ch3.button("⬜", on_click=clear_cons, args=(cons_list,), key="btn_c_clr", help=t("deselect_all"))

                        for item in cons_list:
                            k = f"chk_t_{item}"
                            if k not in st.session_state: st.session_state[k] = True
                            if st.checkbox(item, key=k): sel_t.append(item)

                    with col_gen:
                        gh1, gh2, gh3 = st.columns([4, 1, 1])
                        gh1.markdown(f'<span class="filter-header">{t("mode_gen")}</span>', unsafe_allow_html=True)
                        gh2.button("☑️", on_click=select_gen, args=(gen_list,), key="btn_g_all", help=t("select_all"))
                        gh3.button("⬜", on_click=clear_gen, args=(gen_list,), key="btn_g_clr", help=t("deselect_all"))

                        for item in gen_list:
                            k = f"chk_t_{item}"
                            if k not in st.session_state: st.session_state[k] = False 
                            if st.checkbox(item, key=k): sel_t.append(item)

        # 3. PERIOD
        with c3:
            with st.container(border=True):
                st.markdown(f'<span class="filter-header">{t("flt_period")}</span>', unsafe_allow_html=True)
                sel_d = st.date_input("D", [d_min, d_max], label_visibility="collapsed")

    # --- APPLY FILTERS ---
    mask = (df["MeterID"].isin(sel_m)) & (df["Type"].isin(sel_t))
    if len(sel_d) == 2: mask &= (df["Date"] >= sel_d[0]) & (df["Date"] <= sel_d[1])
    df_v = df[mask].copy()
    
    if not df_v.empty:
        grouped = df_v.groupby(["MeterID", "Type"])["Value"]
        df_v["mean"] = grouped.transform("mean")
        df_v["std"] = grouped.transform("std")
        df_v["z_score"] = (df_v["Value"] - df_v["mean"]) / df_v["std"].replace(0, 1)
        df_v["is_anomaly"] = df_v["z_score"].abs() > 3.0

    ui.render_sidebar(nav, df_context=df_v, file_info=st.session_state.get("file_info", []))

    # --- CONTENT RENDER ---
    if df_v.empty:
        st.warning(t("no_data"))
    else:
        # --- KPI SECTION (ALL CUSTOM HTML) ---
        cons_act = df_v[df_v["Suffix"] == 2]["Value"].sum()
        cons_react = df_v[df_v["Suffix"] == 4]["Value"].sum()
        peak_val = df_v[df_v["Suffix"] == 2]["Value"].max()
        if pd.isna(peak_val): peak_val = 0
        
        cos_phi = cons_act / math.sqrt(cons_act**2 + cons_react**2) if cons_act > 0 else 0
        
        gen_act = df_v[df_v["Suffix"] == 1]["Value"].sum()
        gen_react = df_v[df_v["Suffix"] == 3]["Value"].sum()
        
        tm = st.session_state["theme_mode"]

        with st.container(border=True):
            k1, k2, k3, k4, k5, k6 = st.columns(6)
            
            # 1. Consumption Active (Green Arrow UP)
            with k1:
                st.caption(f"{t('kpi_act_name')} ({t('kpi_act_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{cons_act:,.0f}".replace(",", " "), t('kpi_cons_label'), tm, is_consumption=True), unsafe_allow_html=True)
            
            # 2. Consumption Reactive (Green Arrow UP)
            with k2:
                st.caption(f"{t('kpi_react_name')} ({t('kpi_react_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{cons_react:,.0f}".replace(",", " "), t('kpi_cons_label'), tm, is_consumption=True), unsafe_allow_html=True)
            
            # 3. Generation Active (Red Arrow DOWN)
            with k3:
                st.caption(f"{t('kpi_act_name')} ({t('kpi_act_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{gen_act:,.0f}".replace(",", " "), t('kpi_gen_label'), tm, is_consumption=False), unsafe_allow_html=True)
            
            # 4. Generation Reactive (Red Arrow DOWN)
            with k4:
                st.caption(f"{t('kpi_react_name')} ({t('kpi_react_suffix')})")
                st.markdown(ui.render_kpi_custom(f"{gen_react:,.0f}".replace(",", " "), t('kpi_gen_label'), tm, is_consumption=False), unsafe_allow_html=True)
            
            # 5. Cos Phi (Standard)
            k5.metric(t("kpi_cos"), f"{cos_phi:.3f}")
            
            # 6. Peak (Standard)
            k6.metric(f"{t('kpi_peak')} ({t('kpi_peak_suffix')})", f"{peak_val:,.0f}".replace(",", " "))

        # --- GRAPHICS PARAMETERS ---
        h = st.session_state["chart_h"]
        w = st.session_state["line_w"]
        l_pos = st.session_state.get("legend_pos_val", "top")
        bw = st.session_state.get("bw_mode", False)
        theme_mode = st.session_state.get("theme_mode", "Light")
        pl_template = "plotly_dark" if theme_mode == "Dark" else "plotly_white"
        
        active_present = df_v["Suffix"].isin([1, 2]).any()
        react_present = df_v["Suffix"].isin([3, 4]).any()
        
        if active_present and not react_present: units_str = " (кВт)"
        elif react_present and not active_present: units_str = " (кВАр)"
        else: units_str = " (кВт / кВАр)"
            
        common_labels = {
            "x": t("ax_date"), 
            "y": t("ax_value") + units_str,
            "bw": bw
        }
        
        if nav == "tab_graph":
            st.caption(t("desc_30m"))
            ctype = st.session_state["chart_type"]
            pts = st.session_state["show_pts"]
            anom = st.session_state["show_anom"]
            res = st.session_state.get("resample_val", "30T")
            
            unique_series = len(df_v[["MeterID", "Type"]].drop_duplicates())
            total_pts = len(df_v)
            pts_per_series = total_pts / (unique_series if unique_series > 0 else 1)
            
            plot_df = df_v
            
            if res == "30T" and pts_per_series > 4000:
                st.toast(t("msg_auto_downsample"), icon="⚠️")
                plot_df = df_v.set_index("DateTime").groupby(["MeterID", "Type"])["Value"].resample("2H").mean().reset_index()
                anom = False
            elif res != "30T":
                plot_df = df_v.set_index("DateTime").groupby(["MeterID", "Type"])["Value"].resample(res).mean().reset_index()
                anom = False
            
            fig = graph_utils.plot_30min_graph(plot_df, h, w, pts, anom, ctype, l_pos, bw, common_labels, pl_template)
            ev = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="box")
            
            sel_range = None
            if ev and "selection" in ev and ev["selection"]:
                 if "box" in ev["selection"] and ev["selection"]["box"]:
                     xs = ev["selection"]["box"][0].get("x", [])
                     if xs: sel_range = [pd.to_datetime(xs[0]), pd.to_datetime(xs[1])]
            
            if sel_range:
                stats_list, time_range = selection_utils.compute_detailed_selection_stats(df_v, sel_range)
                if stats_list:
                    st.markdown(ui.generate_detailed_stats_html(stats_list, time_range), unsafe_allow_html=True)

        elif nav == "tab_daily":
            st.caption(t("desc_daily"))
            fig = graph_utils.plot_daily_bar(df_v, h, l_pos, common_labels, pl_template)
            st.plotly_chart(fig, use_container_width=True)

        elif nav == "tab_matrix":
            st.caption(t("desc_matrix"))
            show_txt = st.session_state.get("show_vals", False)
            fig = graph_utils.plot_heatmap(df_v, h, show_txt, common_labels, pl_template)
            st.plotly_chart(fig, use_container_width=True)

        elif nav == "tab_pq":
            st.caption(t("desc_pq"))
            pq_labels = {"p": t("ax_p") + " (кВт)", "q": t("ax_q") + " (кВАр)", "bw": bw}
            fig = graph_utils.plot_pq_scatter(df_v, h, True, l_pos, bw, pq_labels, pl_template)
            st.plotly_chart(fig, use_container_width=True)

        elif nav == "tab_table":
            st.caption(t("desc_table"))
            st.dataframe(df_v.sort_values("DateTime"), use_container_width=True, height=600)
            c_ex1, c_ex2 = st.columns(2)
            c_ex1.download_button("Excel", export_utils.export_excel_bytes(df_v), "data.xlsx")
            c_ex2.download_button("PDF", export_utils.export_pdf_summary(df_v, st.session_state["file_info"]), "report.pdf")

    # --- FOOTER ---
    ui.render_footer()