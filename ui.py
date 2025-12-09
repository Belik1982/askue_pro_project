import streamlit as st
import streamlit.components.v1 as components
import math
import pandas as pd

# --- СЛОВАРЬ ПЕРЕВОДОВ ---
TRANS = {
    "ru": {
        # ИНТЕРФЕЙС
        "settings": "Настройки",
        "lang": "Язык",
        "font_size": "Шрифт",
        "font_norm": "Норм",
        "font_big": "Крупный",
        "theme": "Тема",
        "theme_light": "Светлая",
        "theme_dark": "Темная",
        "print_btn": "🖨️ Печать страницы",
        "source": "Источник данных",
        "year": "Год",
        "files_loaded_lbl": "Загружено файлов:",
        "clear_data": "🗑️ Очистить все",
        "err_parsing": "Ошибки чтения файлов",
        "msg_auto_downsample": "⚠️ Данных слишком много! Включена авто-агрегация (2ч) для быстродействия.",
        
        # AI
        "ai_sets": "Настройки ИИ (Gemini)",
        "ai_key_err": "Введите API ключ в .streamlit/secrets.toml",
        "ai_ready": "Контекст загружен. Готов отвечать.",
        "ai_load_btn": "📤 Загрузить контекст в ИИ",
        "ai_analyzing": "Анализирую...",
        "ai_q_placeholder": "Задайте вопрос...",
        "chat_head": "Чат с ассистентом",
        "chat_open_btn": "💬",
        
        # ГРАФИКИ
        "chart_h": "Высота графика",
        "line_w": "Толщина линии",
        "chart_type": "Тип графика",
        "show_pts": "Показывать точки (+время)",
        "show_anom": "Показывать аномалии",
        "show_vals": "Показывать значения (текст)",
        "palette": "Цветовая схема",
        "resample": "Детализация",
        "res_original": "Исходная (30 мин)",
        "res_1h": "1 час",
        "res_2h": "2 часа",
        "res_6h": "6 часов",
        "legend_pos": "Легенда",
        "leg_top": "Сверху",
        "leg_right": "Справа",
        "leg_bottom": "Снизу",
        "leg_hide": "Скрыть",
        "bw_mode": "Ч/Б режим (для печати)",
        
        # ВКЛАДКИ
        "tab_graph": "Графики 30мин",
        "tab_daily": "Суточные",
        "tab_matrix": "Матрица",
        "tab_pq": "P vs Q",
        "tab_table": "Таблица",
        
        # ФИЛЬТРЫ
        "flt_meters": "СЧЕТЧИКИ",
        "flt_channels": "КАНАЛЫ",
        "mode_cons": "ПОТРЕБЛЕНИЕ",
        "mode_gen": "ГЕНЕРАЦИЯ",
        "flt_period": "ПЕРИОД",
        "select_all": "Все",
        "deselect_all": "Сброс",
        "no_data": "Нет данных для отображения (проверьте фильтры)",
        
        # KPI & STATS
        "kpi_cons_label": "СПОЖИВАННЯ",
        "kpi_gen_label": "ГЕНЕРАЦІЯ",
        "kpi_act_suffix": "кВт·год",
        "kpi_react_suffix": "кВАр·год",
        "kpi_peak_suffix": "кВт",
        "kpi_act_name": "Актив",
        "kpi_react_name": "Реактив",
        "kpi_cos": "Cos φ",
        "kpi_peak": "Пик",
        
        "stats_header": "Статистика выделенной области",
        "stats_meter": "Канал",
        "stats_sum": "Сумма",
        "stats_avg": "Среднее",
        "stats_minmax": "Мин / Макс",
        
        # AXIS
        "ax_date": "Дата и время",
        "ax_value": "Значение",
        "ax_p": "P (Активная)",
        "ax_q": "Q (Реактивная)",
        
        # DESCRIPTIONS
        "desc_30m": "ℹ️ **График профиля мощности (30 мин).** Показывает динамику нагрузки с высокой детализацией.",
        "desc_daily": "ℹ️ **Суточное потребление.** Агрегированные данные по дням.",
        "desc_matrix": "ℹ️ **Тепловая карта (Матрица).** Визуализация интенсивности: Дни (X) × Часы (Y).",
        "desc_pq": "ℹ️ **P vs Q.** Анализ характера нагрузки.",
        "desc_table": "ℹ️ **Таблица.** Исходный массив данных.",

        # START SCREEN
        "welcome_header": "Добро пожаловать в АСКУЭ Pro ⚡",
        "welcome_sub": "Профессиональная система анализа данных коммерческого учета электроэнергии (формат 30917).",
        "instr_header": "📘 Инструкция: с чего начать?",
        "instr_step1": "**1. Подготовка данных:**",
        "instr_text1": "Скачайте файлы макетов **30917**.",
        "instr_step2": "**2. Загрузка:**",
        "instr_text2": "Перетащите файлы в зону **'Upload'**.",
        "instr_step3": "**3. Анализ:**",
        "instr_text3": "Система построит графики.",
        "feat_header": "🚀 Возможности программы",
        "feat_graph": "📊 **Аналитика:** Детальные профили, суточные графики, тепловые карты.",
        "feat_stats": "📐 **Умная статистика:** Выделите участок — получите сумму и среднее.",
        "ai_header": "🤖 ИИ-Ассистент",
        "ai_desc": "Помощь в интерпретации.",
        "ai_how": "Кнопка 💬 внизу справа.",
        "ai_ex1": "- *\"Почему пик 15-го?\"*",
        "ai_ex2": "- *\"Есть ли аномалии?\"*",
        "ai_ex3": "- *\"Сравни будни и выходные.\"*"
    },
    "ua": {
        # ІНТЕРФЕЙС
        "settings": "Налаштування",
        "lang": "Мова",
        "font_size": "Шрифт",
        "font_norm": "Норм",
        "font_big": "Вел",
        "theme": "Тема",
        "theme_light": "Світла",
        "theme_dark": "Темна",
        "print_btn": "🖨️ Друк сторінки",
        "source": "Джерело даних",
        "year": "Рік",
        "files_loaded_lbl": "Завантажено файлів:",
        "clear_data": "🗑️ Очистити все",
        "err_parsing": "Помилки читання файлів",
        "msg_auto_downsample": "⚠️ Даних забагато! Увімкнено авто-агрегацію (2год) для швидкодії.",

        # AI
        "ai_sets": "Налаштування ШІ (Gemini)",
        "ai_key_err": "Введіть API ключ",
        "ai_ready": "Контекст завантажено.",
        "ai_load_btn": "📤 Завантажити контекст",
        "ai_analyzing": "Аналізую...",
        "ai_q_placeholder": "Задайте питання...",
        "chat_head": "Чат з асистентом",
        "chat_open_btn": "💬",

        # ГРАФІКИ
        "chart_h": "Висота графіка",
        "line_w": "Товщина лінії",
        "chart_type": "Тип графіка",
        "show_pts": "Показувати точки (+час)",
        "show_anom": "Показувати аномалії",
        "show_vals": "Показувати значення (текст)",
        "palette": "Кольорова схема",
        "resample": "Деталізація",
        "res_original": "Вихідна (30 хв)",
        "res_1h": "1 год",
        "res_2h": "2 год",
        "res_6h": "6 год",
        "legend_pos": "Легенда",
        "leg_top": "Зверху",
        "leg_right": "Справа",
        "leg_bottom": "Знизу",
        "leg_hide": "Приховати",
        "bw_mode": "Ч/Б режим (для друку)",

        # ВКЛАДКИ
        "tab_graph": "Графіки 30хв",
        "tab_daily": "Добові",
        "tab_matrix": "Матриця",
        "tab_pq": "P vs Q",
        "tab_table": "Таблиця",

        # ФІЛЬТРИ
        "flt_meters": "ЛІЧИЛЬНИКИ",
        "flt_channels": "КАНАЛИ",
        "mode_cons": "СПОЖИВАННЯ",
        "mode_gen": "ГЕНЕРАЦІЯ",
        "flt_period": "ПЕРІОД",
        "select_all": "Всі",
        "deselect_all": "Скинути",
        "no_data": "Немає даних",
        "kpi_cons_label": "СПОЖИВАННЯ",
        "kpi_gen_label": "ГЕНЕРАЦІЯ",
        "kpi_act_suffix": "кВт·год",
        "kpi_react_suffix": "кВАр·год",
        "kpi_peak_suffix": "кВт",
        "kpi_act_name": "Актив",
        "kpi_react_name": "Реактив",
        "kpi_cos": "Cos φ",
        "kpi_peak": "Пік",

        "stats_header": "Статистика виділеної області",
        "stats_meter": "Канал",
        "stats_sum": "Сума",
        "stats_avg": "Середнє",
        "stats_minmax": "Мін / Макс",

        # AXIS
        "ax_date": "Дата і час",
        "ax_value": "Значення",
        "ax_p": "P (Активна)",
        "ax_q": "Q (Реактивна)",

        # DESCRIPTIONS
        "desc_30m": "ℹ️ **Графік профілю потужності (30 хв).** Динаміка навантаження.",
        "desc_daily": "ℹ️ **Добове споживання.** Агреговані дані.",
        "desc_matrix": "ℹ️ **Теплова карта.** Дні (X) × Години (Y).",
        "desc_pq": "ℹ️ **P vs Q.** Аналіз характеру навантаження.",
        "desc_table": "ℹ️ **Таблиця.** Вихідний масив.",

        # START SCREEN
        "welcome_header": "Вітаємо в АСКОЕ Pro ⚡",
        "welcome_sub": "Система професійного аналізу даних (формат 30917).",
        "instr_header": "📘 Інструкція: з чого почати?",
        "instr_step1": "**1. Підготовка даних:**",
        "instr_text1": "Завантажте файли макетів **30917**.",
        "instr_step2": "**2. Завантаження:**",
        "instr_text2": "Перетягніть файли в зону **'Upload'**.",
        "instr_step3": "**3. Аналіз:**",
        "instr_text3": "Система побудує графіки.",
        "feat_header": "🚀 Можливості програми",
        "feat_graph": "📊 **Аналітика:** Детальні профілі, добові графіки, матриці.",
        "feat_stats": "📐 **Розумна статистика:** Виділіть ділянку — отримайте суму.",
        "ai_header": "🤖 ШІ-Асистент",
        "ai_desc": "Допомога в інтерпретації.",
        "ai_how": "Кнопка 💬 внизу праворуч.",
        "ai_ex1": "- *\"Чому пік 15-го?\"*",
        "ai_ex2": "- *\"Чи є аномалії?\"*",
        "ai_ex3": "- *\"Порівняй будні та вихідні.\"*"
    }
}

def t(key):
    lang = st.session_state.get("lang", "ua")
    return TRANS.get(lang, TRANS["ua"]).get(key, key)

def apply_custom_css(font_scale=1.0):
    base_size = int(16 * font_scale)
    metric_size = int(24 * font_scale)
    
    st.markdown(f"""
        <style>
            html, body, [class*="css"] {{ font-size: {base_size}px; }}
            div[data-testid="stMetricValue"] {{ font-size: {metric_size}px !important; font-weight: 600; }}
            .block-container {{ padding-top: 3.5rem !important; padding-bottom: 2rem !important; }}
            
            div[data-testid="stCheckbox"] {{ min-height: 1.5rem; }}
            div[data-testid="stButton"] button {{ height: 1.8rem; line-height: 1; padding: 0 10px; }}
            
            .filter-header {{ font-size: 0.8rem; font-weight: 700; text-transform: uppercase; color: #0068c9; margin-bottom: 5px; border-bottom: 2px solid #eee; padding-bottom: 2px; display: block; }}
            .dark-theme .filter-header {{ color: #4fa8ff; border-bottom: 2px solid #444; }}
            div[data-testid="stVerticalBlockBorderWrapper"] > div > div {{ min-height: 180px; }}

            /* CUSTOM KPI STYLE */
            .kpi-custom-val {{ font-size: {metric_size}px; font-weight: 600; color: #333; line-height: 1.2; }}
            .kpi-custom-label {{ font-size: 0.8rem; margin-top: 0px; font-weight: 500; background-color: transparent; }}
            .dark-theme .kpi-custom-val {{ color: #fff; }}
            .kpi-green {{ color: #09ab3b; }} .kpi-red {{ color: #d93025; }} .dark-theme .kpi-green {{ color: #2ecc71; }} .dark-theme .kpi-red {{ color: #ff6b6b; }}

            /* FILE GRID */
            .file-grid-wrapper {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 2px; margin-bottom: 10px; }}
            .file-card {{ background-color: rgba(128, 128, 128, 0.1); border: 1px solid rgba(128, 128, 128, 0.2); border-radius: 3px; padding: 2px 1px; text-align: center; overflow: hidden; cursor: help; }}
            .file-icon {{ font-size: 0.85rem; line-height: 1; margin-bottom: 0px; }}
            .file-name {{ font-size: 0.65rem; font-weight: normal; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; line-height: 1.1; padding: 0 1px; color: inherit; }}
            
            /* TABLE STATS & HEADERS */
            .stats-wrapper {{ display: flex; justify-content: center; width: 100%; margin-top: 15px; }}
            .stats-container {{ border: 1px solid #777; border-radius: 4px; overflow: hidden; width: fit-content; min-width: 60%; max-width: 100%; box-shadow: 0 2px 6px rgba(0,0,0,0.1); }}
            .stats-header-row {{ background-color: #333; color: #fff; padding: 6px 12px; font-weight: bold; font-size: 0.85rem; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; }}
            .stats-table {{ width: 100%; border-collapse: collapse; font-size: 0.75rem; white-space: nowrap; }}
            .stats-table th {{ background-color: rgba(128, 128, 128, 0.1); font-weight: 700; color: #444; padding: 6px 12px; border-bottom: 2px solid #555; text-align: left; }}
            .dark-theme .stats-table th {{ background-color: rgba(255, 255, 255, 0.1); color: #ddd; }}
            .stats-table td {{ padding: 4px 12px; border-bottom: 1px solid #555; text-align: left; }}
            .row-alt {{ background-color: rgba(128,128,128,0.1); }}

            /* FOOTER */
            .app-footer {{ width: 100%; text-align: center; font-size: 0.7rem; color: #999; margin-top: 3rem; padding-top: 1rem; border-top: 1px solid #eee; font-family: sans-serif; }}
            .dark-theme .app-footer {{ color: #666; border-top: 1px solid #333; }}

            /* CHAT WIDGET */
            #chat-fab-container {{ position: fixed; bottom: 25px; right: 25px; z-index: 10001; }}
            #chat-window-container {{ position: fixed; bottom: 100px; right: 25px; width: 380px; height: 550px; background-color: white; border-radius: 12px; box-shadow: 0 5px 20px rgba(0,0,0,0.25); z-index: 10000; border: 1px solid #e0e0e0; display: flex; flex-direction: column; }}
            .dark-theme #chat-window-container {{ background-color: #262730; border: 1px solid #444; }}
            #chat-drag-handle {{ width: 100%; padding: 10px; background-color: #f0f2f6; cursor: move; border-bottom: 1px solid #e0e0e0; border-top-left-radius: 12px; border-top-right-radius: 12px; text-align: center; font-weight: bold; }}
            .dark-theme #chat-drag-handle {{ background-color: #31333f; border-bottom: 1px solid #444; }}

            /* ========================================= */
            /* CSS ДЛЯ ПЕЧАТИ (TOTAL RESET)              */
            /* ========================================= */
            @media print {{
                /* 1. Скрываем лишнее */
                section[data-testid="stSidebar"], 
                header, 
                .stDeployButton, 
                footer, 
                [data-testid="stToolbar"],
                button, 
                #chat-fab-container, 
                #chat-window-container {{
                    display: none !important;
                }}
                
                /* 2. Настройки страницы */
                @page {{
                    size: landscape;
                    margin: 0.5cm;
                }}
                
                /* 3. ОБНУЛЕНИЕ ПРОКРУТКИ И ВЫСОТЫ */
                html, body {{
                    height: auto !important;
                    min-height: 100% !important;
                    width: 100% !important;
                    overflow: visible !important;
                    position: static !important;
                }}
                
                /* 4. РАЗБЛОКИРОВКА КОНТЕЙНЕРОВ STREAMLIT */
                /* Ключевое: stApp и его дети часто имеют fixed/absolute и overflow:hidden */
                [data-testid="stApp"],
                [data-testid="stAppViewContainer"], 
                [data-testid="stMain"],
                [data-testid="stVerticalBlock"] {{
                    overflow: visible !important;
                    height: auto !important;
                    position: static !important;
                    display: block !important;
                }}
                
                /* 5. МАСШТАБИРОВАНИЕ КОНТЕНТА */
                .block-container {{
                    max-width: 100% !important;
                    width: 100% !important;
                    padding: 0 !important;
                    margin: 0 !important;
                    zoom: 60% !important; /* Уменьшили до 60% для надежности */
                    overflow: visible !important;
                }}
                
                /* 6. PLOTLY FIX */
                .js-plotly-plot, .plot-container, .main-svg {{
                    width: 100% !important;
                    height: auto !important;
                }}

                /* 7. ФУТЕР */
                .app-footer {{
                    position: fixed;
                    bottom: 0;
                    left: 0;
                    width: 100%;
                    background: white;
                    border-top: 1px solid #ccc;
                    display: block !important;
                    z-index: 9999;
                    font-size: 8px;
                    padding: 2px;
                }}
                
                .stats-wrapper {{
                    justify-content: center !important;
                }}
            }}
        </style>
    """, unsafe_allow_html=True)

def render_kpi_custom(value_str, label, theme_mode, is_consumption=True):
    theme_cls = "dark-theme" if theme_mode == "Dark" else ""
    if is_consumption: color_cls = "kpi-green"; arrow = "↑"
    else: color_cls = "kpi-red"; arrow = "↓"
    return f'<div class="{theme_cls}" style="line-height: 1.2;"><div class="kpi-custom-val">{value_str}</div><div class="kpi-custom-label {color_cls}">{arrow} {label}</div></div>'

def render_start_screen():
    st.markdown(f"# {t('welcome_header')}")
    st.markdown(f"#### {t('welcome_sub')}")
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"### {t('instr_header')}")
        st.markdown(t('instr_step1')); st.caption(t('instr_text1'))
        st.markdown(t('instr_step2')); st.caption(t('instr_text2'))
        st.markdown(t('instr_step3')); st.caption(t('instr_text3'))
    with c2:
        st.markdown(f"### {t('feat_header')}")
        st.markdown(t('feat_graph')); st.markdown(t('feat_stats'))
        st.markdown("---")
        st.markdown(f"### {t('ai_header')}")
        st.caption(t('ai_desc')); st.markdown(t('ai_how'))

def render_file_grid(file_info):
    if not file_info: return
    st.caption(f"**{t('files_loaded_lbl')} {len(file_info)}**")
    cards = "".join([f'<div class="file-card" title="{f["name"]} ({f["size"]})"><div class="file-icon">📄</div><div class="file-name">{f["name"]}</div></div>' for f in file_info])
    st.markdown(f'<div class="file-grid-wrapper">{cards}</div>', unsafe_allow_html=True)

def generate_detailed_stats_html(stats_list, time_range):
    if not stats_list: return ""
    rows = ""
    for idx, s in enumerate(stats_list):
        rc = "row-alt" if idx % 2 != 0 else ""
        sum_str = f"{s['sum']:,.0f}".replace(",", " ")
        rows += f'<tr class="{rc}"><td><b>{s["name"]}</b></td><td>{sum_str}</td><td>{s["avg"]:.2f}</td><td>{s["min"]:.1f} / {s["max"]:.1f}</td></tr>'
    t_str = f"{time_range[0].strftime('%d.%m %H:%M')} - {time_range[1].strftime('%d.%m %H:%M')}"
    return f"""
    <div class="stats-wrapper">
        <div class="stats-container">
            <div class="stats-header-row">
                <div style="text-align: left;">{t_str}</div>
                <div style="text-align: center;">📊 {t("stats_header")}</div>
                <div></div>
            </div>
            <table class="stats-table">
                <thead>
                    <tr>
                        <th>{t("stats_meter")}</th>
                        <th>{t("stats_sum")}</th>
                        <th>{t("stats_avg")}</th>
                        <th>{t("stats_minmax")}</th>
                    </tr>
                </thead>
                <tbody>{rows}</tbody>
            </table>
        </div>
    </div>
    """

def render_footer():
    theme_cls = "dark-theme" if st.session_state.get("theme_mode", "Light") == "Dark" else ""
    st.markdown(f'<div class="app-footer {theme_cls}">&copy; Розроблено <b>Byelotserkovsky A.</b> за допомогою ШІ для використання службою ЕМЕС АТ "ЕФЕКТ"</div>', unsafe_allow_html=True)

def render_sidebar(df_context=None, file_info=None):
    with st.sidebar:
        l = st.radio("Lang", ["Українська", "Русский"], horizontal=True, label_visibility="collapsed")
        st.session_state["lang"] = "ua" if l == "Українська" else "ru"

        with st.expander(f"⚙️ {t('settings')}", expanded=True):
            f_mode = st.radio(t("font_size"), [t("font_norm"), t("font_big")], horizontal=True)
            apply_custom_css(1.25 if f_mode == t("font_big") else 1.0)
            
            th_mode = st.radio(t("theme"), [t("theme_light"), t("theme_dark")], horizontal=True)
            st.session_state["theme_mode"] = "Dark" if th_mode == t("theme_dark") else "Light"
            
            st.session_state["bw_mode"] = st.checkbox(t("bw_mode"), value=st.session_state.get("bw_mode", False))

            nav = st.session_state.get("nav_tab", "tab_graph") 
            if nav == "tab_graph":
                st.session_state["chart_type"] = st.selectbox(t("chart_type"), ["Line", "Step", "Spline", "Area", "Bar", "Scatter"])
                
                import graph_utils
                palette_options = list(graph_utils.PALETTES.keys())
                st.session_state["palette_name"] = st.selectbox(t("palette"), palette_options, index=0)
                
                res_opts = {t("res_original"): "30T", t("res_1h"): "1H", t("res_2h"): "2H", t("res_6h"): "6H"}
                st.session_state["resample_val"] = res_opts[st.selectbox(t("resample"), list(res_opts.keys()))]
                st.session_state["line_w"] = st.slider(t("line_w"), 1, 5, 2)
                st.session_state["show_pts"] = st.checkbox(t("show_pts"))
                st.session_state["show_anom"] = st.checkbox(t("show_anom"))
            elif nav == "tab_matrix":
                st.session_state["show_vals"] = st.checkbox(t("show_vals"), value=False)
                # Независимый выбор палитры для матрицы
                import graph_utils
                heatmap_opts = list(graph_utils.PALETTE_TO_HEATMAP.keys())
                st.session_state["heatmap_palette_name"] = st.selectbox(t("palette"), heatmap_opts, index=0)

            st.session_state["chart_h"] = st.slider(t("chart_h"), 300, 1000, 500, 50)
            st.markdown("---")
            components.html(f"""<button onclick="window.parent.print()" style="width: 100%; padding: 6px; background-color: #ff4b4b; color: white; border: none; border-radius: 4px; font-weight: bold; font-size: 14px; cursor: pointer;">{t('print_btn')}</button>""", height=45)

        with st.expander(f"📂 {t('source')}", expanded=False):
            st.number_input(t("year"), 2000, 2100, 2025)
            if file_info:
                render_file_grid(file_info)
                if st.button(t("clear_data"), use_container_width=True):
                    st.session_state["data_df"] = pd.DataFrame()
                    st.session_state["file_info"] = []
                    st.rerun()

def render_chat_html_js():
    theme_class = "dark-theme" if st.session_state.get("theme_mode", "Light") == "Dark" else ""
    chat_html = f"""
    <div id="chat-window-container" class="{theme_class}" style="display: none;">
        <div id="chat-drag-handle">{t('chat_head')}</div>
        <div id="streamlit-chat-content"></div>
    </div>
    <script>
        const chatWindow = document.getElementById('chat-window-container');
        const dragHandle = document.getElementById('chat-drag-handle');
        let isDragging = false;
        let offsetX = 0, offsetY = 0;
        if(dragHandle && chatWindow) {{
            dragHandle.addEventListener('mousedown', (e) => {{
                isDragging = true;
                offsetX = e.clientX - chatWindow.getBoundingClientRect().left;
                offsetY = e.clientY - chatWindow.getBoundingClientRect().top;
                chatWindow.style.cursor = 'grabbing';
                document.body.style.userSelect = 'none';
            }});
            document.addEventListener('mousemove', (e) => {{
                if (!isDragging) return;
                const x = Math.min(Math.max(0, e.clientX - offsetX), window.innerWidth - chatWindow.offsetWidth);
                const y = Math.min(Math.max(0, e.clientY - offsetY), window.innerHeight - chatWindow.offsetHeight);
                chatWindow.style.right = 'auto'; chatWindow.style.bottom = 'auto';
                chatWindow.style.left = `${{x}}px`; chatWindow.style.top = `${{y}}px`;
            }});
            document.addEventListener('mouseup', () => {{
                isDragging = false;
                if(chatWindow) chatWindow.style.cursor = 'default';
                document.body.style.userSelect = 'auto';
            }});
        }}
    </script>
    """
    components.html(chat_html, height=0)