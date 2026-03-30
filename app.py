"""
Dashboard Gerencial — Carteira Transfast CTE
NETZ Asset Management
"""

import datetime
import os

import pandas as pd
import streamlit as st
import yaml
from yaml.loader import SafeLoader

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Faz Capital CTE · NETZ Asset",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS — Netz Asset Brand ────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

/* ── Base ── */
html, body, [class*="css"], .stApp {
    font-family: 'IBM Plex Sans', sans-serif !important;
}
.stApp {
    background-color: #ffffff;
}

/* ── Topo ── */
header[data-testid="stHeader"] {
    background-color: #ffffff;
    border-bottom: 1px solid #e4f3ff;
}

/* ── Botão expandir sidebar (quando recolhida) ── */
[data-testid="collapsedControl"] {
    background-color: #001b5c !important;
    border-right: 3px solid #ff965a !important;
}
[data-testid="collapsedControl"] svg {
    fill: white !important;
    color: white !important;
}
[data-testid="collapsedControl"] button {
    background-color: #001b5c !important;
    color: white !important;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background-color: #001b5c !important;
}
section[data-testid="stSidebar"] > div:first-child {
    background-color: #001b5c !important;
}
section[data-testid="stSidebar"] * {
    color: white !important;
}

/* Inputs da sidebar: fundo sutil, sem chamar atenção */
section[data-testid="stSidebar"] .stSelectbox > div > div,
section[data-testid="stSidebar"] .stMultiSelect > div > div {
    background-color: rgba(255,255,255,0.08) !important;
    border-color: rgba(255,255,255,0.18) !important;
}
section[data-testid="stSidebar"] input[type="text"],
section[data-testid="stSidebar"] input[type="date"],
section[data-testid="stSidebar"] input {
    background-color: rgba(255,255,255,0.93) !important;
    color: #4a4a4a !important;
    border-color: rgba(255,255,255,0.30) !important;
}
/* Caixas de data (stDateInput) — texto e fundo */
section[data-testid="stSidebar"] [data-testid="stDateInput"] > div {
    background-color: rgba(255,255,255,0.93) !important;
    border-color: rgba(255,255,255,0.30) !important;
    border-radius: 6px !important;
}
section[data-testid="stSidebar"] [data-testid="stDateInput"] p,
section[data-testid="stSidebar"] [data-testid="stDateInput"] span,
section[data-testid="stSidebar"] [data-testid="stDateInput"] div[data-baseweb],
section[data-testid="stSidebar"] [data-testid="stDateInput"] [data-testid="stDateInputField"] {
    color: #4a4a4a !important;
}
/* Label "Vencimento" acima da caixa — mantém branco */
section[data-testid="stSidebar"] [data-testid="stDateInput"] label,
section[data-testid="stSidebar"] .stDateInput > label,
section[data-testid="stSidebar"] .stSelectbox > label,
section[data-testid="stSidebar"] .stTextInput > label {
    color: white !important;
}
/* File uploader na sidebar — compacto e discreto */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background-color: rgba(255,255,255,0.05) !important;
    border: 1px dashed rgba(255,255,255,0.18) !important;
    border-radius: 6px !important;
    padding: 2px 4px !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    padding: 6px 8px !important;
    min-height: unset !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
    padding: 6px 8px !important;
    min-height: unset !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] * {
    color: #4a4a4a !important;
    font-size: 0.78rem !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] small {
    display: none !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] section,
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
    background-color: rgba(255,255,255,0.93) !important;
    border-radius: 4px !important;
}
section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background-color: rgba(255,255,255,0.93) !important;
    border: 1px solid rgba(255,255,255,0.30) !important;
    color: #4a4a4a !important;
    border-radius: 4px !important;
    padding: 2px 10px !important;
    font-size: 0.78rem !important;
}
section[data-testid="stSidebar"] .stButton > button {
    background-color: #ff965a !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    width: 100% !important;
    padding: 0.45rem 1rem !important;
    transition: background-color 0.2s ease, box-shadow 0.2s ease !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #e8854a !important;
    box-shadow: 0 4px 14px rgba(255,150,90,0.4) !important;
}

/* ── Inputs da área principal — fundo limpo + texto navy ── */
.stTextInput > div > div,
.stSelectbox > div > div,
.stDateInput > div > div {
    background-color: #ffffff !important;
    border-color: #d0daf0 !important;
    border-radius: 6px !important;
}
/* Texto dentro dos inputs da área principal */
section[data-testid="stMain"] input,
section[data-testid="stMain"] textarea,
section[data-testid="stMain"] select,
section[data-testid="stMain"] [data-baseweb="select"] span,
section[data-testid="stMain"] [data-baseweb="input"] input,
section[data-testid="stMain"] .stTextInput input,
section[data-testid="stMain"] .stSelectbox span,
section[data-testid="stMain"] .stDateInput input {
    color: #001b5c !important;
}
/* Labels dos inputs na área principal */
section[data-testid="stMain"] .stTextInput label,
section[data-testid="stMain"] .stSelectbox label,
section[data-testid="stMain"] .stDateInput label,
section[data-testid="stMain"] .stNumberInput label {
    color: #001b5c !important;
}

/* ── Formulário de login — fundo neutro/limpo ── */
div[data-testid="stForm"],
section[data-testid="stMain"] div[data-testid="stForm"] {
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}
/* Inputs do login com texto visível */
div[data-testid="stForm"] input,
div[data-testid="stForm"] label,
div[data-testid="stForm"] p,
div[data-testid="stForm"] span,
div[data-testid="stForm"] div {
    color: #001b5c !important;
}
div[data-testid="stForm"] input {
    background-color: #ffffff !important;
    border-color: #d0daf0 !important;
}
div[data-testid="stForm"] [data-baseweb="input"] {
    background-color: #ffffff !important;
    border-color: #d0daf0 !important;
}

/* ── Dataframe — fundo branco limpo ── */
[data-testid="stDataFrame"] > div {
    background-color: #ffffff !important;
    border-radius: 8px !important;
    border: 1px solid #e4f3ff !important;
}

/* ── Headings ── */
h1, h2, h3, h4 {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #001b5c !important;
}
h1 { font-weight: 300 !important; letter-spacing: -0.02em !important; }
h2 { font-weight: 500 !important; }
h3 { font-weight: 600 !important; }

/* ── Botões de download ── */
.stDownloadButton > button {
    background-color: #001b5c !important;
    color: white !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    transition: background-color 0.2s ease !important;
}
.stDownloadButton > button:hover {
    background-color: #002a8a !important;
}

/* ── KPI Cards ── */
.kpi-card {
    background: #ffffff;
    border-left: 4px solid #001b5c;
    border-radius: 0 10px 10px 0;
    padding: 18px 22px 16px 20px;
    box-shadow: 0 2px 14px rgba(0,27,92,0.07);
    margin-bottom: 4px;
    transition: box-shadow 0.2s ease, transform 0.2s ease;
}
.kpi-card:hover {
    box-shadow: 0 6px 24px rgba(0,27,92,0.13);
    transform: translateY(-1px);
}
.kpi-card.kpi-accent {
    border-left-color: #ff965a;
}
.kpi-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #838383;
    margin-bottom: 6px;
    font-family: 'IBM Plex Sans', sans-serif;
}
.kpi-value {
    font-size: 1.9rem;
    font-weight: 700;
    color: #001b5c;
    font-family: 'IBM Plex Sans', sans-serif;
    line-height: 1.1;
}
.kpi-value-md {
    font-size: 1.3rem !important;
}
.kpi-sub {
    font-size: 0.75rem;
    color: #838383;
    margin-top: 4px;
    font-family: 'IBM Plex Sans', sans-serif;
}

/* ── Divisores de seção ── */
.section-divider {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 36px 0 18px 0;
}
.section-divider-line {
    flex: 1;
    height: 1px;
    background: #e4f3ff;
}
.section-divider-title {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #001b5c;
    font-family: 'IBM Plex Sans', sans-serif;
    white-space: nowrap;
}

/* ── Mensagens ── */
.stAlert {
    border-radius: 8px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
}

/* ── Tabela ── */
.stDataFrame {
    border: 1px solid #e4f3ff !important;
    border-radius: 8px !important;
}

/* ── Login page ── */
div[data-testid="stForm"] {
    background: white;
    border-radius: 12px;
    padding: 8px 0 4px 0;
}

/* ── Botão Sair no header (ao lado dos 3 pontos) ── */
.netz-logout-link {
    position: fixed;
    top: 0.52rem;
    right: 3.6rem;
    z-index: 99999;
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 0.75rem;
    font-weight: 500;
    color: #838383;
    text-decoration: none;
    padding: 5px 9px;
    border-radius: 5px;
    transition: color 0.18s ease, background 0.18s ease;
    letter-spacing: 0.02em;
}
.netz-logout-link:hover {
    color: #001b5c;
    background: #f0f4ff;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_config() -> dict:
    path = "auth/users.yaml"

    # No Streamlit Cloud, recria o arquivo a partir dos Secrets
    if not os.path.exists(path) and "users_yaml" in st.secrets:
        os.makedirs("auth", exist_ok=True)
        with open(path, "w") as f:
            f.write(st.secrets["users_yaml"])

    if not os.path.exists(path):
        st.error(
            "⚠️ Arquivo de configuração não encontrado. "
            "Execute `python scripts/create_users.py` para criá-lo."
        )
        st.stop()
    with open(path) as f:
        return yaml.load(f, Loader=SafeLoader)


def _section(title: str) -> None:
    st.markdown(f"""
    <div class="section-divider">
        <span class="section-divider-title">◆ {title}</span>
        <div class="section-divider-line"></div>
    </div>
    """, unsafe_allow_html=True)


def _apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    filtered = df.copy()

    # Filtro de período (Data de Vencimento)
    date_range = st.session_state.get("f_date_range")
    if date_range and len(date_range) == 2 and "data_vencimento" in filtered.columns:
        start = pd.Timestamp(date_range[0])
        end   = pd.Timestamp(date_range[1])
        mask  = filtered["data_vencimento"].between(start, end, inclusive="both")
        filtered = filtered[mask | filtered["data_vencimento"].isna()]

    # Filtro de status
    sel_status = st.session_state.get("f_status", "Todos")
    if sel_status and sel_status != "Todos" and "status" in filtered.columns:
        filtered = filtered[filtered["status"] == sel_status]

    # Filtro de devedor (dropdown — match exato)
    devedor_q = st.session_state.get("f_devedor", "Todos")
    if devedor_q and devedor_q != "Todos" and "devedor" in filtered.columns:
        filtered = filtered[filtered["devedor"] == devedor_q]

    return filtered


# ── Sidebar ───────────────────────────────────────────────────────────────────

def _render_sidebar(authenticator, name: str, role: str, df: pd.DataFrame, mtime) -> None:
    # Cabeçalho / logo SVG real (versão negativa — branca sobre fundo navy)
    st.markdown("""
    <div style="padding: 6px 0 22px 0; border-bottom: 1px solid rgba(255,255,255,0.12);
                margin-bottom: 18px;">
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2186.99 1080"
             style="height:36px; width:auto; display:block;">
          <rect fill="#ff965a" x="558.88" y="485.08" width="104.37" height="104.37"
                transform="translate(663.26 1349.26) rotate(-135)"/>
          <polygon fill="#ffffff" points="684.87 684.87 832.48 537.27 832.48 389.66 684.87 537.27 684.87 684.87"/>
          <polygon fill="#ffffff" points="389.66 684.87 537.27 537.27 537.27 389.66 389.66 537.27 389.66 684.87"/>
          <path fill="#ffffff" d="M1096.23,437.44c-40.75,0-71.65,33.25-75.87,79.14v-73.52h-40.28v241.66h40.28v-157.83c0-37.46,23.41-56.67,57.14-56.67,40.27,0,57.14,26.23,57.14,56.67v157.83h40.28v-157.83c0-51.05-33.72-89.45-78.68-89.45Z"/>
          <path fill="#ffffff" d="M1319.63,437.43c-66.51,0-110.06,51.05-110.06,126.45s43.55,126.46,110.06,126.46c53.86,0,92.26-34.19,105.38-86.18h-41.69c-10.77,31.84-34.19,51.52-63.69,51.52-38.41,0-66.98-34.19-69.78-84.31h179.84c0-85.23-42.16-133.94-110.06-133.94ZM1252.19,538.6c7.49-40.28,33.72-66.51,67.44-66.51s59.95,26.23,67.44,66.51h-134.88Z"/>
          <path fill="#ffffff" d="M1527.56,389.66h-40.28v53.39h-41.21v34.66h41.21v147.52c0,38.88,22.02,59.48,63.7,59.48h17.8v-34.66h-18.27c-14.99,0-22.95-8.44-22.95-24.83v-147.52h41.22v-34.66h-41.22v-53.39Z"/>
          <polygon fill="#ffffff" points="1797.32 443.21 1603.43 443.21 1603.43 477.71 1780.28 477.71 1603.43 618.6 1603.43 684.87 1797.32 684.87 1797.32 650.06 1620.48 650.06 1797.32 514 1797.32 443.21"/>
        </svg>
        <div style="font-size:0.65rem; color:rgba(255,255,255,0.55);
                    letter-spacing:0.1em; text-transform:uppercase; margin-top:7px;">
            Asset Management
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Info do usuário
    role_label = "◆ Admin" if role == "admin" else "◆ Visualizador"
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.07); border-radius:8px;
                padding:11px 14px; margin-bottom:18px;">
        <div style="font-size:0.65rem; text-transform:uppercase; letter-spacing:0.08em;
                    color:rgba(255,255,255,0.45); margin-bottom:3px;">Conectado como</div>
        <div style="font-weight:600; font-size:0.95rem; color:white;">{name}</div>
        <div style="font-size:0.75rem; color:#ff965a; margin-top:2px;">{role_label}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Última atualização — visível para todos ───────────────────────────────
    dt_str = datetime.datetime.fromtimestamp(mtime).strftime("%d/%m/%Y %H:%M") if mtime else "—"
    st.markdown(f"""
    <div style="margin-bottom:16px;">
        <div style="font-size:0.65rem; text-transform:uppercase; letter-spacing:0.08em;
                    color:rgba(255,255,255,0.45); margin-bottom:3px;">Última atualização</div>
        <div style="font-size:0.85rem; color:rgba(255,255,255,0.85);">{dt_str}</div>
    </div>
    """, unsafe_allow_html=True)

    # Painel admin
    if role == "admin":
        if st.button("↺ Recarregar dados", key="btn_reload"):
            st.cache_data.clear()
            st.rerun()

        # ── Upload de nova planilha ────────────────────────────────────────────
        st.markdown("""
        <div style="font-size:0.65rem; text-transform:uppercase; letter-spacing:0.08em;
                    color:rgba(255,255,255,0.45); margin:16px 0 6px 0;">
            ◆ Atualizar carteira
        </div>
        """, unsafe_allow_html=True)

        uploaded = st.file_uploader(
            "Enviar nova planilha",
            type=["xlsx"],
            key="upload_carteira",
            label_visibility="collapsed",
        )
        if uploaded is not None:
            os.makedirs("data", exist_ok=True)
            with open("data/Carteira_Transfast.xlsx", "wb") as f:
                f.write(uploaded.read())
            st.cache_data.clear()
            st.success("✓ Planilha atualizada!")
            st.rerun()

        st.markdown("<div style='margin-bottom:6px;'></div>", unsafe_allow_html=True)

    # ── Filtros ───────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="font-size:0.65rem; text-transform:uppercase; letter-spacing:0.1em;
                color:rgba(255,255,255,0.45); margin:4px 0 12px 0;">◆ Filtros</div>
    """, unsafe_allow_html=True)

    if df is not None and not df.empty:
        # Período (Data de Vencimento)
        if "data_vencimento" in df.columns and df["data_vencimento"].notna().any():
            min_d = df["data_vencimento"].dropna().min().date()
            max_d = df["data_vencimento"].dropna().max().date()
            st.date_input(
                "Vencimento",
                value=(min_d, max_d),
                min_value=min_d,
                max_value=max_d,
                format="DD/MM/YYYY",
                key="f_date_range",
            )

        # Status
        if "status" in df.columns:
            statuses = ["Todos"] + sorted(df["status"].dropna().unique().tolist())
            st.selectbox("Status", statuses, key="f_status")

        # Devedor (dropdown com busca)
        if "devedor" in df.columns:
            opcoes = ["Todos"] + sorted(df["devedor"].dropna().unique().tolist())
            st.selectbox("Buscar devedor", opcoes, key="f_devedor")

    # Logout
    st.markdown(
        "<hr style='border-color:rgba(255,255,255,0.1); margin:20px 0;'>",
        unsafe_allow_html=True,
    )
    authenticator.logout("Sair", "sidebar")

    st.markdown("""
    <div style="padding-top:14px; font-size:0.65rem;
                color:rgba(255,255,255,0.25); text-align:center;">
        NETZ Asset © 2026
    </div>
    """, unsafe_allow_html=True)


# ── Main dashboard ────────────────────────────────────────────────────────────

def _render_dashboard(df: pd.DataFrame, filtered: pd.DataFrame) -> None:
    from components.kpis   import render_kpis
    from components.charts import render_charts
    from components.table  import render_table

    # Header
    st.markdown("""
    <div style="padding:4px 0 22px 0; border-bottom:2px solid #e4f3ff; margin-bottom:28px;">
        <div style="display:flex; align-items:baseline; gap:14px; flex-wrap:wrap;">
            <h1 style="margin:0; font-size:1.8rem; font-weight:300;
                       color:#001b5c; letter-spacing:-0.02em;">
                Carteira de CTE
            </h1>
            <span style="font-size:0.85rem; color:#ff965a; font-weight:600;
                         letter-spacing:0.04em;">◆ Transfast Soluções em Transportes</span>
        </div>
        <p style="margin:6px 0 0 0; color:#838383; font-size:0.875rem;">
            Certificados de Transporte de Exportação — Visão Gerencial
        </p>
    </div>
    """, unsafe_allow_html=True)

    if df is None or df.empty:
        st.markdown("""
        <div style="background:#e4f3ff; border-radius:10px; padding:24px 28px;
                    border-left:4px solid #001b5c;">
            <div style="font-weight:600; color:#001b5c; margin-bottom:6px; font-size:1rem;">
                ◆ Arquivo de dados não encontrado
            </div>
            <div style="color:#838383; font-size:0.9rem; line-height:1.6;">
                Adicione <code>data/Carteira_Transfast.xlsx</code> ao servidor
                e clique em <strong>↺ Recarregar dados</strong> no menu lateral.
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # KPIs
    render_kpis(filtered)

    # Gráficos
    _section("Análise Visual")
    render_charts(filtered)

    # Tabela
    _section("Detalhamento de Contratos")
    render_table(filtered)


# ── Login page ────────────────────────────────────────────────────────────────

def _render_login(authenticator) -> None:
    # Centraliza usando colunas
    _, center, _ = st.columns([1, 1.1, 1])
    with center:
        st.markdown("""
        <div style="text-align:center; padding:52px 0 28px 0;">
            <div style="display:flex; justify-content:center; align-items:center;">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2186.99 1080"
                     style="height:48px; width:auto; display:block;">
                  <rect fill="#ff965a" x="558.88" y="485.08" width="104.37" height="104.37"
                        transform="translate(663.26 1349.26) rotate(-135)"/>
                  <polygon fill="#001b5c" points="684.87 684.87 832.48 537.27 832.48 389.66 684.87 537.27 684.87 684.87"/>
                  <polygon fill="#001b5c" points="389.66 684.87 537.27 537.27 537.27 389.66 389.66 537.27 389.66 684.87"/>
                  <path fill="#001b5c" d="M1096.23,437.44c-40.75,0-71.65,33.25-75.87,79.14v-73.52h-40.28v241.66h40.28v-157.83c0-37.46,23.41-56.67,57.14-56.67,40.27,0,57.14,26.23,57.14,56.67v157.83h40.28v-157.83c0-51.05-33.72-89.45-78.68-89.45Z"/>
                  <path fill="#001b5c" d="M1319.63,437.43c-66.51,0-110.06,51.05-110.06,126.45s43.55,126.46,110.06,126.46c53.86,0,92.26-34.19,105.38-86.18h-41.69c-10.77,31.84-34.19,51.52-63.69,51.52-38.41,0-66.98-34.19-69.78-84.31h179.84c0-85.23-42.16-133.94-110.06-133.94ZM1252.19,538.6c7.49-40.28,33.72-66.51,67.44-66.51s59.95,26.23,67.44,66.51h-134.88Z"/>
                  <path fill="#001b5c" d="M1527.56,389.66h-40.28v53.39h-41.21v34.66h41.21v147.52c0,38.88,22.02,59.48,63.7,59.48h17.8v-34.66h-18.27c-14.99,0-22.95-8.44-22.95-24.83v-147.52h41.22v-34.66h-41.22v-53.39Z"/>
                  <polygon fill="#001b5c" points="1797.32 443.21 1603.43 443.21 1603.43 477.71 1780.28 477.71 1603.43 618.6 1603.43 684.87 1797.32 684.87 1797.32 650.06 1620.48 650.06 1797.32 514 1797.32 443.21"/>
                </svg>
            </div>
            <div style="font-size:0.68rem; color:#838383; letter-spacing:0.12em;
                        text-transform:uppercase; margin-top:8px;">
                Asset Management
            </div>
            <div style="font-size:1rem; color:#001b5c; font-weight:300;
                        margin-top:20px; letter-spacing:-0.01em;">
                Faz Capital — CTE Dashboard
            </div>
            <div style="width:32px; height:3px; background:#ff965a;
                        margin:14px auto 0 auto; border-radius:2px;"></div>
        </div>
        """, unsafe_allow_html=True)

        try:
            authenticator.login()
        except Exception:
            # Cookie inválido (usuário removido ou expirado) — limpa sessão silenciosamente
            for key in ("authentication_status", "username", "name", "login_time"):
                st.session_state.pop(key, None)

        auth_status = st.session_state.get("authentication_status")
        if auth_status is False:
            st.error("Usuário ou senha incorretos.")

    st.markdown("""
    <div style="text-align:center; margin-top:48px; color:#bdbdbd;
                font-size:0.75rem; font-family:'IBM Plex Sans',sans-serif;">
        ◆ NETZ Asset — Soluções Financeiras
    </div>
    """, unsafe_allow_html=True)


# ── Entry point ───────────────────────────────────────────────────────────────

_SESSION_TIMEOUT = datetime.timedelta(hours=1)


def main() -> None:
    import streamlit_authenticator as stauth

    # ── Logout via query param (botão Sair no header) ─────────────────────────
    if st.query_params.get("logout"):
        st.query_params.clear()
        for key in ("authentication_status", "username", "name", "login_time"):
            st.session_state.pop(key, None)
        st.rerun()

    config        = _load_config()
    authenticator = stauth.Authenticate(
        config["credentials"],
        config["cookie"]["name"],
        config["cookie"]["key"],
        1 / 24,  # cookie expira em 1 hora (independente do valor no yaml)
    )

    auth_status = st.session_state.get("authentication_status")

    # ── Não autenticado ───────────────────────────────────────────────────────
    if not auth_status:
        _render_login(authenticator)
        return

    # ── Verificação ativa de expiração de sessão ──────────────────────────────
    now = datetime.datetime.now()
    if "login_time" not in st.session_state:
        st.session_state["login_time"] = now

    elapsed = now - st.session_state["login_time"]
    if elapsed >= _SESSION_TIMEOUT:
        for key in ("authentication_status", "username", "name", "login_time"):
            st.session_state.pop(key, None)
        st.warning("Sua sessão expirou após 1 hora. Faça login novamente.")
        st.rerun()

    # ── Botão Sair flutuante ao lado dos 3 pontos ─────────────────────────────
    st.markdown(
        '<a class="netz-logout-link" href="?logout=true">Sair</a>',
        unsafe_allow_html=True,
    )

    # ── Autenticado ───────────────────────────────────────────────────────────
    from utils.data_loader import load_data

    username = st.session_state.get("username", "")
    name     = st.session_state.get("name", username)
    role     = (
        config["credentials"]["usernames"]
        .get(username, {})
        .get("role", "viewer")
    )

    df, mtime = load_data()

    with st.sidebar:
        _render_sidebar(authenticator, name, role, df, mtime)

    filtered = _apply_filters(df) if df is not None else None
    _render_dashboard(df, filtered)


if __name__ == "__main__":
    main()
