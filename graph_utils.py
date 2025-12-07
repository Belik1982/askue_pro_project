import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import math

# --- НАСТРОЙКИ СТИЛЕЙ ---

COLOR_PALETTE = [
    "#636EFA", "#EF553B", "#00CC96", "#AB63FA", "#FFA15A", 
    "#19D3F3", "#FF6692", "#B6E880", "#FF97FF", "#FECB52"
]

# Стили линий для 30-минутного графика (Ч/Б)
LINE_STYLES = [
    dict(dash="solid", marker="circle"),       
    dict(dash="longdash", marker="square"),  
    dict(dash="dot", marker="diamond"),        
    dict(dash="dashdot", marker="cross"),    
    dict(dash="dash", marker="x"),             
]

# Паттерны штриховки для столбчатых диаграмм (Ч/Б)
BAR_PATTERNS = ["/", "\\", "x", "-", "|", "+", "."]

def get_line_style(index, bw_mode):
    """Возвращает цвет, тип линии и маркер для линейных графиков."""
    if bw_mode:
        style = LINE_STYLES[index % len(LINE_STYLES)]
        return "black", style["dash"], style["marker"]
    else:
        color = COLOR_PALETTE[index % len(COLOR_PALETTE)]
        return color, "solid", "circle"

def configure_legend(fig, pos):
    if not pos:
        fig.update_layout(showlegend=False)
        return
    fig.update_layout(showlegend=True)
    if pos == "top":
        fig.update_layout(legend=dict(orientation="h", y=1.1, x=0, xanchor="left", yanchor="bottom"))
    elif pos == "bottom":
        fig.update_layout(legend=dict(orientation="h", y=-0.4, x=0, xanchor="left", yanchor="top"))
    elif pos == "right":
        fig.update_layout(legend=dict(orientation="v", y=1, x=1.02, xanchor="left", yanchor="top"))

def get_axis_style(bw_mode):
    """Возвращает стиль для осей (рамки), чтобы визуализировать зоны захвата."""
    line_color = "#333" if bw_mode else "#888"
    grid_color = "#bbb" if bw_mode else "#ddd"
    return dict(
        showline=True,      # Рисовать линию оси
        linewidth=2,        # Сделать её жирной
        linecolor=line_color,
        mirror=True,        # Рисовать рамку со всех сторон (зеркально)
        showgrid=True,
        gridcolor=grid_color,
        griddash="dot"
    )

def plot_30min_graph(df, height, line_width, show_points, show_anomalies, chart_type, legend_pos, bw_mode, labels, template):
    fig = go.Figure()
    series_keys = sorted(df.groupby(["MeterID", "Type"]).groups.keys())
    
    for i, (meter, typ) in enumerate(series_keys):
        sub = df[(df["MeterID"] == meter) & (df["Type"] == typ)]
        if sub.empty: continue
        
        color, dash_style, marker_sym = get_line_style(i, bw_mode)
        name = f"{meter} {typ}"
        mode = "lines"
        if show_points and chart_type != "Bar": 
            mode = "lines+markers"
        
        if chart_type == "Area":
            fig.add_trace(go.Scatter(
                x=sub["DateTime"], y=sub["Value"], mode=mode, fill='tozeroy', name=name,
                line=dict(width=line_width, color=color, dash=dash_style),
                marker=dict(symbol=marker_sym, size=6)
            ))
        elif chart_type == "Bar":
            marker_settings = dict(color=color)
            if bw_mode:
                pattern_shape = BAR_PATTERNS[i % len(BAR_PATTERNS)]
                marker_settings = dict(
                    color="white", line=dict(color="black", width=1),
                    pattern=dict(shape=pattern_shape, fgcolor="black")
                )
            fig.add_trace(go.Bar(x=sub["DateTime"], y=sub["Value"], name=name, marker=marker_settings))
        else: # Line
            fig.add_trace(go.Scatter(
                x=sub["DateTime"], y=sub["Value"], mode=mode, name=name,
                line=dict(width=line_width, color=color, dash=dash_style),
                marker=dict(symbol=marker_sym, size=6)
            ))
        
        if show_anomalies and "is_anomaly" in sub.columns:
            anom = sub[sub["is_anomaly"]]
            if not anom.empty:
                anom_color = "black" if bw_mode else "red"
                fig.add_trace(go.Scatter(
                    x=anom["DateTime"], y=anom["Value"], mode="markers",
                    marker=dict(color=anom_color, size=10, symbol="x-thin" if bw_mode else "x"),
                    name=f"{name} (Anomaly)", showlegend=False, hoverinfo="x+y+name"
                ))

    # --- НАСТРОЙКА ОСЕЙ С ВИЗУАЛИЗАЦИЕЙ ГРАНИЦ ---
    axis_style = get_axis_style(bw_mode)
    
    # Настройка X
    x_config = axis_style.copy()
    x_config.update(dict(
        title=labels.get("x", "Date"), 
        tickformat="%d.%m", 
        dtick=86400000.0,
        # Включаем Range Slider (явный ползунок снизу)
        rangeslider=dict(visible=True, thickness=0.08) 
    ))
    if (df["DateTime"].max() - df["DateTime"].min()).days > 20: del x_config["dtick"]

    # Настройка Y
    y_config = axis_style.copy()
    y_config.update(dict(
        title=labels.get("y", "Value"),
        fixedrange=False # Разрешаем зум по Y (хотя он включен по умолчанию)
    ))

    fig.update_layout(
        height=height, template=template, hovermode="x unified", dragmode="select", 
        margin=dict(t=30, b=20, l=40, r=40), 
        xaxis=x_config,
        yaxis=y_config
    )
    configure_legend(fig, legend_pos)
    return fig

def plot_daily_bar(df, height, legend_pos, labels, template):
    daily = df.groupby(["Date", "Type", "MeterID"])["Value"].sum().reset_index()
    fig = go.Figure()
    
    bw_mode = labels.get("bw", False)
    groups = daily.groupby(["MeterID", "Type"])
    sorted_groups = sorted(groups.groups.keys())
    
    for i, key in enumerate(sorted_groups):
        sub = groups.get_group(key)
        meter, typ = key
        
        if bw_mode:
            pattern_shape = BAR_PATTERNS[i % len(BAR_PATTERNS)]
            marker_settings = dict(color="white", line=dict(color="black", width=1.5),
                                   pattern=dict(shape=pattern_shape, fgcolor="black", solidity=0.6))
        else:
            color = COLOR_PALETTE[i % len(COLOR_PALETTE)]
            marker_settings = dict(color=color)

        fig.add_trace(go.Bar(x=sub["Date"], y=sub["Value"], name=f"{meter} {typ}", marker=marker_settings))

    axis_style = get_axis_style(bw_mode)
    x_config = axis_style.copy()
    x_config.update(dict(title=labels.get("x", "Date"), tickformat="%d.%m", dtick=86400000.0))
    y_config = axis_style.copy()
    y_config.update(dict(title=labels.get("y", "Value")))

    fig.update_layout(
        height=height, template=template, margin=dict(t=20, b=20), barmode="group",
        xaxis=x_config, yaxis=y_config
    )
    configure_legend(fig, legend_pos)
    return fig

def plot_heatmap(df, height, show_text, labels, template):
    if df.empty: return go.Figure()
    m = df["MeterID"].iloc[0]
    t = df["Type"].iloc[0]
    sub = df[(df["MeterID"] == m) & (df["Type"] == t)].copy()
    sub["TimeStr"] = sub["Time"].apply(lambda x: x.strftime("%H:%M"))
    sub["DateStr"] = sub["Date"].apply(lambda x: x.strftime("%d.%m"))
    piv = sub.pivot_table(index="TimeStr", columns="DateStr", values="Value", aggfunc="sum")
    piv.index = pd.to_datetime(piv.index, format="%H:%M").time
    piv = piv.sort_index()
    piv.index = [tm.strftime("%H:%M") for tm in piv.index]
    
    colorscale = "RdYlGn_r"
    if labels.get("bw", False): colorscale = "Greys"

    fig = px.imshow(
        piv, aspect="auto", color_continuous_scale=colorscale, 
        labels=dict(x=labels.get("x", "Date"), y="Time", color=labels.get("y", "Value")),
        text_auto=show_text
    )
    fig.update_xaxes(dtick=1)
    fig.update_layout(height=height, title=f"{m} {t}", template=template)
    return fig

def plot_pq_scatter(df, height, show_cos, legend_pos, bw_mode, labels, template):
    df_c = df[df["Suffix"].isin([2, 4])]
    if df_c.empty: return go.Figure()
    piv = df_c.pivot_table(index=["DateTime", "MeterID"], columns="Suffix", values="Value").reset_index()
    if 2 not in piv.columns or 4 not in piv.columns: return go.Figure()
    piv["TimeStr"] = piv["DateTime"].dt.strftime("%Y-%m-%d %H:%M")
    
    fig = go.Figure()
    meters = sorted(piv["MeterID"].unique())
    for i, m in enumerate(meters):
        d = piv[piv["MeterID"] == m]
        color, _, marker_sym = get_line_style(i, bw_mode)
        fig.add_trace(go.Scatter(
            x=d[2], y=d[4], mode='markers', name=m,
            marker=dict(symbol=marker_sym, size=8, opacity=0.7, color=color),
            customdata=d["TimeStr"], hovertemplate="P: %{x}<br>Q: %{y}<br>Time: %{customdata}"
        ))

    axis_style = get_axis_style(bw_mode)
    fig.update_layout(
        xaxis=dict(**axis_style, title=labels.get("p", "P")), 
        yaxis=dict(**axis_style, title=labels.get("q", "Q")),
        height=height, template=template
    )
    
    if show_cos:
        mx = piv[2].max() if not piv.empty else 100
        slope = math.tan(math.acos(0.96))
        fig.add_trace(go.Scatter(x=[0, mx], y=[0, mx*slope], mode="lines", 
                                 line=dict(color="black" if bw_mode else "green", dash="dash"), 
                                 name="Cos φ 0.96"))
    
    configure_legend(fig, legend_pos)
    return fig