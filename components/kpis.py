"""
Cards de resumo executivo (KPIs) — Carteira Transfast CTE.
"""

import pandas as pd
import streamlit as st


def _brl(value: float) -> str:
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def _intbr(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def render_kpis(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        st.warning("Sem dados para exibir.")
        return

    # ── Valores ──────────────────────────────────────────────────────────────
    total_contratos = len(df)

    valor_face_total = df["valor_face"].sum() if "valor_face" in df.columns else 0.0
    tac_total        = df["vlr_tac"].sum()    if "vlr_tac"   in df.columns else 0.0

    # Total a receber: títulos em aberto (status "Aberta" ou similar)
    a_receber_val = 0.0
    n_abertos     = 0
    if "status" in df.columns and "valor_face" in df.columns:
        mask_aberto = df["status"].str.strip().str.lower().isin(
            ["aberta", "aberto", "não", "nao", "n", "aguardando recebimento"]
        )
        a_receber_val = df.loc[mask_aberto, "valor_face"].sum()
        n_abertos     = int(mask_aberto.sum())

    # ── Strings formatadas ────────────────────────────────────────────────────
    total_str      = _intbr(total_contratos)
    face_str       = _brl(valor_face_total)
    tac_str        = _brl(tac_total)
    a_receber_str  = _brl(a_receber_val)
    n_abertos_str  = _intbr(n_abertos)

    # ── Render ────────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total de Contratos</div>
            <div class="kpi-value">{total_str}</div>
            <div class="kpi-sub">na carteira filtrada</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Valor de Face</div>
            <div class="kpi-value kpi-value-md">{face_str}</div>
            <div class="kpi-sub">soma da carteira</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="kpi-card kpi-accent">
            <div class="kpi-label">Receita TAC</div>
            <div class="kpi-value kpi-value-md">{tac_str}</div>
            <div class="kpi-sub">receita gerada pelas TACs</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total a Receber</div>
            <div class="kpi-value kpi-value-md">{a_receber_str}</div>
            <div class="kpi-sub">{n_abertos_str} título{"s" if n_abertos != 1 else ""} em aberto</div>
        </div>
        """, unsafe_allow_html=True)
