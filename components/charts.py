"""
Gráficos Plotly — Carteira Transfast CTE.
Paleta Netz Asset: navy #001b5c · coral #ff965a · light blue #e4f3ff
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ── Paleta Netz ───────────────────────────────────────────────────────────────
NAVY       = "#001b5c"
CORAL      = "#ff965a"
LIGHT_BLUE = "#e4f3ff"
DARK_TEXT  = "#2a2a2a"   # texto de eixo/legenda — contraste alto
MID_TEXT   = "#4a4a4a"   # subtítulos e rótulos secundários
FONT       = "IBM Plex Sans, sans-serif"

STATUS_COLORS = {
    "Aguardando Recebimento": CORAL,
    "Recebido":               NAVY,
}

_BASE_LAYOUT = dict(
    font=dict(family=FONT, color=DARK_TEXT, size=12),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(t=48, b=20, l=24, r=24),
    hoverlabel=dict(
        bgcolor="white",
        font_family=FONT,
        font_color=NAVY,
        bordercolor=LIGHT_BLUE,
    ),
)

_TITLE_STYLE = dict(font=dict(size=13, family=FONT, color=NAVY), x=0, xanchor="left")

_AXIS_X = dict(
    showgrid=False,
    tickfont=dict(family=FONT, size=11, color=DARK_TEXT),
    linecolor="#cccccc",
    tickcolor="#cccccc",
)
_AXIS_Y = dict(
    showgrid=True,
    gridcolor="rgba(200,215,235,0.6)",
    tickfont=dict(family=FONT, size=11, color=DARK_TEXT),
    linecolor="#cccccc",
)


def render_charts(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        return

    col_left, col_right = st.columns([1, 1.5])

    # ── 1. Donut — Distribuição por Pagamento ─────────────────────────────────
    with col_left:
        if "status" in df.columns and "valor_face" in df.columns:
            hoje = pd.Timestamp.today().normalize()
            tmp_d = df.copy()

            def _cat(row):
                if str(row["status"]).strip().lower() in ("paga", "pago", "sim", "s"):
                    return "Pago"
                venc = row.get("data_vencimento")
                if pd.isna(venc) or pd.Timestamp(venc) >= hoje:
                    return "A vencer"
                return "Vencido"

            tmp_d["categoria"] = tmp_d.apply(_cat, axis=1)

            grp_d = (
                tmp_d.groupby("categoria")["valor_face"]
                .sum()
                .reset_index()
            )

            _PAG_COLORS = {"Pago": NAVY, "A vencer": CORAL, "Vencido": "#c0392b"}
            colors = [_PAG_COLORS.get(s, "#bdbdbd") for s in grp_d["categoria"]]
            total_val = grp_d["valor_face"].sum()
            total_fmt = f"R$ {total_val/1_000:.0f}k" if total_val >= 1_000 else f"R$ {total_val:,.0f}"

            fig = go.Figure(go.Pie(
                labels=grp_d["categoria"],
                values=grp_d["valor_face"],
                hole=0.62,
                marker_colors=colors,
                marker_line=dict(color="white", width=3),
                textinfo="percent",
                textfont=dict(family=FONT, size=13, color="white"),
                hovertemplate="<b>%{label}</b><br>R$ %{value:,.2f} · %{percent}<extra></extra>",
            ))

            fig.update_layout(
                **_BASE_LAYOUT,
                title=dict(text="Distribuição por Pagamento", **_TITLE_STYLE),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.2,
                    xanchor="center",
                    x=0.5,
                    font=dict(family=FONT, size=12, color=DARK_TEXT),
                ),
                height=320,
            )
            fig.add_annotation(
                text=f"<b>{total_fmt}</b><br><span style='font-size:11px'>em carteira</span>",
                x=0.5, y=0.5,
                font=dict(size=18, family=FONT, color=NAVY),
                showarrow=False,
                align="center",
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    # ── 2. Barras — Receita TAC por Mês ──────────────────────────────────────
    with col_right:
        if "data_integralizacao" in df.columns and "vlr_tac" in df.columns:
            tac_monthly = (
                df.dropna(subset=["data_integralizacao"])
                .assign(mes=df["data_integralizacao"].dt.to_period("M"))
                .groupby("mes")["vlr_tac"]
                .sum()
                .reset_index()
            )
            tac_monthly["mes_dt"]  = tac_monthly["mes"].dt.to_timestamp()
            tac_monthly["mes_str"] = tac_monthly["mes_dt"].dt.strftime("%b/%Y")
            tac_monthly = tac_monthly.sort_values("mes_dt")

            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=tac_monthly["mes_str"],
                y=tac_monthly["vlr_tac"],
                marker_color=CORAL,
                marker_line_width=0,
                text=[f"R$ {v:,.0f}".replace(",", ".") for v in tac_monthly["vlr_tac"]],
                textposition="outside",
                textfont=dict(family=FONT, size=11, color=DARK_TEXT),
                hovertemplate="<b>%{x}</b><br>Receita TAC: R$ %{y:,.2f}<extra></extra>",
                name="Receita TAC",
            ))

            fig.update_layout(
                **_BASE_LAYOUT,
                title=dict(text="Receita TAC por Mês (R$)", **_TITLE_STYLE),
                xaxis={**_AXIS_X},
                yaxis={**_AXIS_Y, "tickprefix": "R$ ", "tickformat": ",.0f"},
                showlegend=False,
                height=320,
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    # ── 3. Volume de Operações por Mês ────────────────────────────────────────
    cols_vol = {"data_integralizacao", "valor_face", "vlr_tac", "tac_pct"}
    if cols_vol.issubset(df.columns):
        tmp_vol = df.dropna(subset=["data_integralizacao"]).copy()
        tmp_vol["mes"] = tmp_vol["data_integralizacao"].dt.to_period("M")

        monthly = (
            tmp_vol.groupby("mes")
            .agg(
                valor_total=("valor_face", "sum"),
                qtd=("valor_face", "count"),
                tac_medio=("tac_pct", "mean"),
            )
            .reset_index()
        )
        monthly["mes_dt"]  = monthly["mes"].dt.to_timestamp()
        monthly["mes_str"] = monthly["mes_dt"].dt.strftime("%b/%Y")
        monthly = monthly.sort_values("mes_dt").reset_index(drop=True)

        fig = go.Figure()

        # Barras: valor total
        fig.add_trace(go.Bar(
            x=monthly["mes_str"],
            y=monthly["valor_total"],
            name="Valor de Face",
            marker_color=NAVY,
            marker_line_width=0,
            opacity=0.90,
            yaxis="y",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Valor de Face: R$ %{y:,.2f}<extra></extra>"
            ),
        ))

        # Linha: quantidade de operações — eixo direito
        fig.add_trace(go.Scatter(
            x=monthly["mes_str"],
            y=monthly["qtd"],
            name="Qtd Operações",
            mode="lines+markers+text",
            line=dict(color=CORAL, width=2.5),
            marker=dict(color=CORAL, size=7, line=dict(color="white", width=1.5)),
            text=monthly["qtd"].astype(str),
            textposition="top center",
            textfont=dict(family=FONT, size=11, color=CORAL),
            yaxis="y2",
            hovertemplate="<b>%{x}</b><br>%{y} operações<extra></extra>",
        ))

        _layout_vol = {**_BASE_LAYOUT, "margin": dict(t=52, b=32, l=24, r=64)}
        fig.update_layout(
            **_layout_vol,
            title=dict(text="Volume de Operações por Mês", **_TITLE_STYLE),
            xaxis=dict(**_AXIS_X),
            yaxis=dict(
                **_AXIS_Y,
                tickprefix="R$ ",
                tickformat=",.0f",
                title=dict(
                    text="Valor de Face (R$)",
                    font=dict(family=FONT, size=10, color=DARK_TEXT),
                ),
            ),
            yaxis2=dict(
                showgrid=False,
                tickfont=dict(family=FONT, size=11, color=CORAL),
                linecolor=CORAL,
                overlaying="y",
                side="right",
                title=dict(
                    text="Qtd Operações",
                    font=dict(family=FONT, size=10, color=CORAL),
                ),
                rangemode="tozero",
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                font=dict(family=FONT, size=11, color=DARK_TEXT),
                bgcolor="rgba(0,0,0,0)",
            ),
            height=370,
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    # ── 4. Barras horizontais — Valor de Face por Devedor (CNPJ raiz) ─────────
    if "devedor" in df.columns and "cnpj_devedor" in df.columns and "valor_face" in df.columns:
        tmp = df.copy()

        # Extrai CNPJ raiz (8 primeiros dígitos numéricos)
        tmp["cnpj_raiz"] = (
            tmp["cnpj_devedor"]
            .fillna("")
            .astype(str)
            .str.replace(r"[^\d]", "", regex=True)
            .str[:8]
        )
        tmp = tmp[tmp["cnpj_raiz"].str.len() == 8]

        if not tmp.empty:
            # Para cada CNPJ raiz, usa o nome do devedor com maior valor de face
            nome_principal = (
                tmp.sort_values("valor_face", ascending=False)
                .groupby("cnpj_raiz")["devedor"]
                .first()
                .reset_index()
                .rename(columns={"devedor": "devedor_display"})
            )
            grp = (
                tmp.groupby("cnpj_raiz")["valor_face"]
                .sum()
                .reset_index()
                .merge(nome_principal, on="cnpj_raiz")
                .sort_values("valor_face", ascending=True)
                .reset_index(drop=True)
            )
            grp["devedor_display"] = grp["devedor_display"].str.slice(0, 45)

            # Gradiente de cor: mais escuro = maior valor
            n = len(grp)
            intensidades = [(0.22 + 0.78 * i / max(n - 1, 1)) for i in range(n)]
            cores = [f"rgba(0,27,92,{v:.2f})" for v in intensidades]

            _layout_cnpj = {**_BASE_LAYOUT, "margin": dict(t=52, b=48, l=10, r=150)}
            fig = go.Figure(go.Bar(
                x=grp["valor_face"],
                y=grp["devedor_display"],
                orientation="h",
                marker_color=cores,
                marker_line_width=0,
                text=[
                    f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                    for v in grp["valor_face"]
                ],
                textposition="outside",
                textfont=dict(family=FONT, size=10, color=DARK_TEXT),
                hovertemplate="<b>%{y}</b><br>Valor de Face: R$ %{x:,.2f}<extra></extra>",
                cliponaxis=False,
            ))

            fig.update_layout(
                **_layout_cnpj,
                title=dict(
                    text="Valor de Face Total por Devedor (agrupado por CNPJ raiz)",
                    **_TITLE_STYLE,
                ),
                xaxis={
                    **_AXIS_X,
                    "showgrid": True,
                    "gridcolor": "rgba(200,215,235,0.6)",
                    "tickprefix": "R$ ",
                    "tickformat": ",.0f",
                    "title": dict(
                        text="Valor de Face (R$)",
                        font=dict(family=FONT, size=11, color=DARK_TEXT),
                        standoff=10,
                    ),
                },
                yaxis={**_AXIS_Y, "showgrid": False, "automargin": True},
                height=max(420, len(grp) * 38 + 110),
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    # ── 5. Funil — Aging da Carteira ──────────────────────────────────────────
    if "aging" in df.columns and "valor_face" in df.columns:
        paid = df[df["aging"].notna()].copy()

        if not paid.empty:
            _BUCKETS = [
                ("Antecipado",  lambda a: a < 0,           "#1a6b3c"),  # verde escuro
                ("No prazo",    lambda a: a == 0,           NAVY),       # navy
                ("1 – 3 dias",  lambda a: (a >= 1) & (a <= 3),  "#f0a500"),  # âmbar
                ("4 – 7 dias",  lambda a: (a >= 4) & (a <= 7),  CORAL),      # coral
                ("8 – 15 dias", lambda a: (a >= 8) & (a <= 15), "#d9534f"),   # vermelho
                ("+15 dias",    lambda a: a > 15,           "#8b0000"),  # vermelho escuro
            ]

            rows = []
            for label, condition, color in _BUCKETS:
                mask = condition(paid["aging"])
                subset = paid[mask]
                if len(subset) > 0:
                    rows.append({
                        "bucket":      label,
                        "qtd":         len(subset),
                        "valor_total": subset["valor_face"].sum(),
                        "color":       color,
                    })

            if rows:
                funnel_df = pd.DataFrame(rows)
                total_qtd = funnel_df["qtd"].sum()

                customdata = [
                    [r["qtd"], r["valor_total"], r["qtd"] / total_qtd * 100]
                    for _, r in funnel_df.iterrows()
                ]

                fig = go.Figure(go.Funnel(
                    y=funnel_df["bucket"],
                    x=funnel_df["qtd"],
                    textposition="inside",
                    textinfo="value+percent total",
                    textfont=dict(family=FONT, size=12, color="white"),
                    marker=dict(
                        color=funnel_df["color"].tolist(),
                        line=dict(width=1.5, color="white"),
                    ),
                    customdata=customdata,
                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Contratos: %{x}<br>"
                        "Valor de Face: R$ %{customdata[1]:,.2f}<br>"
                        "Participação: %{customdata[2]:.1f}%"
                        "<extra></extra>"
                    ),
                    connector=dict(line=dict(color="rgba(0,27,92,0.15)", width=1)),
                ))

                _layout_funnel = {**_BASE_LAYOUT, "margin": dict(t=52, b=20, l=20, r=20)}
                fig.update_layout(
                    **_layout_funnel,
                    title=dict(text="Aging da Carteira — Pontualidade de Pagamento", **_TITLE_STYLE),
                    height=380,
                )
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
