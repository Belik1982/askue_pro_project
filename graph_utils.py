import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import math

# --- НАСТРОЙКИ СТИЛЕЙ И ПАЛИТР ---

PALETTES = {
    "Default": ["#636EFA", "#EF553B", "#00CC96", "#AB63FA", "#FFA15A", "#19D3F3", "#FF6692", "#B6E880"],
    "Vivid": ["#FF0D0D", "#0051FF", "#00D604", "#FFC400", "#FF00E6", "#00E0E0", "#FF8800"],
    "Neon": ["#00FEFE", "#FE00FE", "#FEFE00", "#00FF00", "#FF0000", "#39FF14"],
    "Pastel": ["#FFB3BA", "#FFDFBA", "#FFFFBA", "#BAFFC9", "#BAE1FF", "#E2F0CB", "#FFDAC1"],
    "Tableau (Pro)": ["#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F", "#EDC948", "#B07AA1", "#FF9DA7", "#9C755F", "#BAB0AC"],
    "G10 (Strict)": ["#3366CC", "#DC3912", "#FF9900", "#109618", "#990099", "#0099C6", "#DD4477", "#66AA00", "#B82E2E", "#316395"],
    "Dark Mode": ["#E0E0E0", "#A0A0A0", "#606060", "#FF5050", "#5050FF", "#50FF50"],
    "Colorblind (Safe)": ["#88CCEE", "#CC6677", "#DDCC77", "#117733", "#332288", "#AA4499", "#44AA99", "#999933", "#882255", "#661100"],
    "High Contrast": ["#000000", "#FFFFFF", "#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#00FFFF", "#FF00FF"]
}

# Соответствие названия палитры -> цветовой шкале Plotly для Heatmap
PALETTE_TO_HEATMAP = {
    "Default": "RdYlGn_r", 
    "Vivid": "Jet", 
    "Neon": "HSV", 
    "Pastel": "Tealrose",
    "Tableau (Pro)": "Blues", 
    "G10 (Strict)": "Viridis", 
    "Dark Mode": "Magma",
    "Colorblind (Safe)": "Cividis", 
    "High Contrast": "Hot"
}

LINE_STYLES_BW = [
    dict(dash="solid", marker="circle"), dict(dash="longdash", marker="square"),  
    dict(dash="dot", marker="diamond"), dict(dash="dashdot", marker="cross"), dict(dash="dash", marker="x")
]
BAR_PATTERNS_BW = ["/", "\\", "x", "-", "|", "+", "."]

def get_style_settings(index, bw_mode, palette_name="Default"):
    if bw_mode:
        style = LINE_STYLES_BW[index % len(LINE_STYLES_BW)]
        return "black", style["dash"], style["marker"]
    else:
        colors = PALETTES.get(palette_name, PALETTES["Default"])
        color = colors[index % len(colors)]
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
    line_color = "#333" if bw_mode else "#888"
    grid_color = "#bbb" if bw_mode else "#ddd"
    return dict(
        showline=True, linewidth=2, linecolor=line_color,
        mirror=True, showgrid=True, gridcolor=grid_color, griddash="dot"
    )

def plot_30min_graph(df, height, line_width, show_points, show_anomalies, chart_type, legend_pos, bw_mode, labels, template, palette_name="Default"):
    fig = go.Figure()
    series_keys = sorted(df.groupby(["MeterID", "Type"]).groups.keys())
    
    for i, (meter, typ) in enumerate(series_keys):
        sub = df[(df["MeterID"] == meter) & (df["Type"] == typ)]
        if sub.empty: continue
        
        color, dash_style, marker_sym = get_style_settings(i, bw_mode, palette_name)
        name = f"{meter} {typ}"
        mode = "lines"
        text_labels = None
        
        if show_points and chart_type != "Bar": 
            mode = "lines+markers+text"
            text_labels = [t.strftime("%H:%M") for t in sub["DateTime"]]
        if chart_type == "Scatter": mode = "markers"
        
        ht = "<b>%{y:,.2f}</b><br>%{x|%d.%m %H:%M}<extra>" + name + "</extra>"
        common = dict(x=sub["DateTime"], y=sub["Value"], name=name, hovertemplate=ht)

        line_shape = 'linear'
        if chart_type == "Step": line_shape = 'hv'
        elif chart_type == "Spline": line_shape = 'spline'

        if chart_type == "Bar":
            ms = dict(color=color)
            if bw_mode:
                pat = BAR_PATTERNS_BW[i % len(BAR_PATTERNS_BW)]
                ms = dict(color="white", line=dict(color="black", width=1), pattern=dict(shape=pat, fgcolor="black"))
            fig.add_trace(go.Bar(**common, marker=ms))
        elif chart_type == "Area":
            fig.add_trace(go.Scatter(**common, mode=mode, fill='tozeroy', line=dict(width=line_width, color=color, dash=dash_style, shape=line_shape), marker=dict(symbol=marker_sym, size=6), text=text_labels, textposition="top center"))
        else:
            fig.add_trace(go.Scatter(**common, mode=mode, line=dict(width=line_width, color=color, dash=dash_style, shape=line_shape), marker=dict(symbol=marker_sym, size=6), text=text_labels, textposition="top center"))
        
        if show_anomalies and "is_anomaly" in sub.columns:
            anom = sub[sub["is_anomaly"]]
            if not anom.empty:
                ac = "black" if bw_mode else "red"
                fig.add_trace(go.Scatter(x=anom["DateTime"], y=anom["Value"], mode="markers", marker=dict(color=ac, size=10, symbol="x-thin" if bw_mode else "x"), name=f"{name} (Anomaly)", showlegend=False, hoverinfo="x+y+name"))

    axis_style = get_axis_style(bw_mode)
    x_config = axis_style.copy()
    x_config.update(dict(title=labels.get("x", "Date"), tickformatstops=[dict(dtickrange=[None, 3600000], value="%H:%M\n%d.%m"), dict(dtickrange=[3600000, 86400000], value="%H:%M\n%d.%m"), dict(dtickrange=[86400000, None], value="%d.%m")], rangeslider=dict(visible=True, thickness=0.08)))
    y_config = axis_style.copy()
    y_config.update(dict(title=labels.get("y", "Value"), fixedrange=False))

    fig.update_layout(
        height=height, template=template, hovermode="x unified", dragmode="select", 
        margin=dict(t=30, b=20, l=40, r=40), xaxis=x_config, yaxis=y_config,
        separators=" ."
    )
    configure_legend(fig, legend_pos)
    return fig

def plot_daily_bar(df, height, legend_pos, labels, template, palette_name="Default"):
    daily = df.groupby(["Date", "Type", "MeterID"])["Value"].sum().reset_index()
    fig = go.Figure()
    bw_mode = labels.get("bw", False)
    groups = daily.groupby(["MeterID", "Type"])
    sorted_groups = sorted(groups.groups.keys())
    
    for i, key in enumerate(sorted_groups):
        sub = groups.get_group(key)
        meter, typ = key
        if bw_mode:
            pat = BAR_PATTERNS_BW[i % len(BAR_PATTERNS_BW)]
            ms = dict(color="white", line=dict(color="black", width=1.5), pattern=dict(shape=pat, fgcolor="black", solidity=0.6))
        else:
            colors = PALETTES.get(palette_name, PALETTES["Default"])
            ms = dict(color=colors[i % len(colors)])
        
        ht = "<b>%{y:,.2f}</b><br>%{x|%d.%m.%Y}<extra>" + f"{meter} {typ}" + "</extra>"
        fig.add_trace(go.Bar(x=sub["Date"], y=sub["Value"], name=f"{meter} {typ}", marker=ms, hovertemplate=ht))

    axis_style = get_axis_style(bw_mode)
    fig.update_layout(
        height=height, template=template, margin=dict(t=20, b=20), barmode="group",
        xaxis=dict(**axis_style, title=labels.get("x", "Date"), tickformat="%d.%m", dtick=86400000.0),
        yaxis=dict(**axis_style, title=labels.get("y", "Value")),
        separators=" ."
    )
    configure_legend(fig, legend_pos)
    return fig

def plot_heatmap(df, height, show_text, labels, template, palette_name="Default"):
    if df.empty: return go.Figure()
    m = df["MeterID"].iloc[0]; t = df["Type"].iloc[0]
    sub = df[(df["MeterID"] == m) & (df["Type"] == t)].copy()
    sub["TimeStr"] = sub["Time"].apply(lambda x: x.strftime("%H:%M"))
    sub["DateStr"] = sub["Date"].apply(lambda x: x.strftime("%d.%m"))
    piv = sub.pivot_table(index="TimeStr", columns="DateStr", values="Value", aggfunc="sum")
    piv.index = pd.to_datetime(piv.index, format="%H:%M").time
    piv = piv.sort_index(); piv.index = [tm.strftime("%H:%M") for tm in piv.index]
    
    scale = "Greys" if labels.get("bw", False) else PALETTE_TO_HEATMAP.get(palette_name, "RdYlGn_r")
    
    # ИСПРАВЛЕНО: text_auto должен быть строкой формата или False (не None)
    text_auto_val = ".1f" if show_text else False

    fig = px.imshow(
        piv, aspect="auto", color_continuous_scale=scale, 
        labels=dict(x=labels.get("x", "Date"), y="Time", color=labels.get("y", "Value")), 
        text_auto=text_auto_val
    )
    fig.update_traces(hovertemplate="Time: %{y}<br>Date: %{x}<br>Value: <b>%{z:,.2f}</b><extra></extra>")
    fig.update_xaxes(dtick=1)
    fig.update_layout(height=height, title=f"{m} {t}", template=template, separators=" .")
    return fig

def plot_pq_scatter(df, height, show_cos, legend_pos, bw_mode, labels, template, palette_name="Default"):
    df_c = df[df["Suffix"].isin([2, 4])]
    if df_c.empty: return go.Figure()
    piv = df_c.pivot_table(index=["DateTime", "MeterID"], columns="Suffix", values="Value").reset_index()
    if 2 not in piv.columns or 4 not in piv.columns: return go.Figure()
    piv["TimeStr"] = piv["DateTime"].dt.strftime("%Y-%m-%d %H:%M")
    
    fig = go.Figure()
    meters = sorted(piv["MeterID"].unique())
    colors = PALETTES.get(palette_name, PALETTES["Default"])
    
    for i, m in enumerate(meters):
        d = piv[piv["MeterID"] == m]
        if bw_mode: c = "black"; sym = get_style_settings(i, True)[2]
        else: c = colors[i % len(colors)]; sym = "circle"
            
        fig.add_trace(go.Scatter(
            x=d[2], y=d[4], mode='markers', name=m,
            marker=dict(symbol=sym, size=8, opacity=0.7, color=c),
            customdata=d["TimeStr"], 
            hovertemplate="P: %{x:,.2f}<br>Q: %{y:,.2f}<br>Time: %{customdata}<extra></extra>"
        ))

    axis_style = get_axis_style(bw_mode)
    fig.update_layout(
        xaxis=dict(**axis_style, title=labels.get("p", "P")), 
        yaxis=dict(**axis_style, title=labels.get("q", "Q")), 
        height=height, template=template,
        separators=" ."
    )
    
    if show_cos:
        mx = piv[2].max() if not piv.empty else 100
        slope = math.tan(math.acos(0.96))
        fig.add_trace(go.Scatter(x=[0, mx], y=[0, mx*slope], mode="lines", line=dict(color="black" if bw_mode else "green", dash="dash"), name="Cos φ 0.96"))
    
    configure_legend(fig, legend_pos)
    return fig