"""
Tabela detalhada da carteira com exportação Excel, CSV e PDF.
"""

import io
import datetime
import pandas as pd
import streamlit as st
from fpdf import FPDF

_COL_LABELS = {
    "cedente":             "Cedente",
    "devedor":             "Devedor",
    "contrato_nf":         "Contrato / NF",
    "data_integralizacao": "Data Integralização",
    "data_vencimento":     "Data Vencimento",
    "data_pagamento":      "Data Pagamento",
    "aging":               "Aging (dias)",
    "valor_face":          "Valor de Face (R$)",
    "preco_aquisicao":     "Preço Aquisição (R$)",
    "vlr_pagamento":       "Vlr Pagamento (R$)",
    "tac_pct":             "TAC (%)",
    "vlr_tac":             "Vlr TAC (R$)",
    "status":              "Pagamento",
}

_HIDE_COLS = {"cnpj_cedente", "cnpj_devedor"}

# Colunas incluídas no PDF (e larguras em mm — total ≤ 267mm em A4 paisagem)
_PDF_COLS = [
    ("devedor",             "Devedor",               62),
    ("contrato_nf",         "Contrato/NF",            24),
    ("data_integralizacao", "Integralização",         26),
    ("data_vencimento",     "Vencimento",             26),
    ("valor_face",          "Valor Face (R$)",        32),
    ("vlr_tac",             "Vlr TAC (R$)",           28),
    ("tac_pct",             "TAC (%)",                18),
    ("status",              "Pagamento",              36),
]


def _brl(val) -> str:
    if pd.isna(val):
        return ""
    try:
        return "R$ " + f"{float(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return str(val)


def _pct(val) -> str:
    if pd.isna(val):
        return ""
    try:
        return f"{float(val) * 100:.2f}%"
    except (ValueError, TypeError):
        return str(val)


# ── PDF ───────────────────────────────────────────────────────────────────────

class _NetzPDF(FPDF):
    def __init__(self, total_rows: int):
        super().__init__(orientation="L", unit="mm", format="A4")
        self._total_rows = total_rows

    def header(self):
        # Faixa navy no topo
        self.set_fill_color(0, 27, 92)
        self.rect(0, 0, 297, 18, "F")
        # Logo texto
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 3)
        self.cell(20, 12, "NETZ", ln=False)
        # Ponto coral
        self.set_text_color(255, 150, 90)
        self.set_font("Helvetica", "B", 14)
        self.cell(4, 12, ".", ln=False)
        # Subtítulo
        self.set_text_color(200, 215, 255)
        self.set_font("Helvetica", "", 9)
        self.cell(50, 12, "Asset Management", ln=False)
        # Título do relatório
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 10)
        self.set_xy(85, 4)
        self.cell(120, 10, "Carteira CTE - Faz Capital", ln=False)
        # Data de geração
        self.set_font("Helvetica", "", 8)
        self.set_text_color(200, 215, 255)
        now_str = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        self.set_xy(210, 4)
        self.cell(77, 5, f"Gerado em: {now_str}", align="R", ln=False)
        self.set_xy(210, 9)
        self.cell(77, 5, f"{self._total_rows} registros exportados", align="R", ln=False)
        self.ln(20)

    def footer(self):
        self.set_y(-10)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(150, 150, 150)
        self.cell(0, 8, f"NETZ Asset Management  |  Pagina {self.page_no()}", align="C")


def _generate_pdf(df: pd.DataFrame) -> bytes:
    pdf = _NetzPDF(total_rows=len(df))
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()

    # ── Cabeçalho da tabela ───────────────────────────────────────────────────
    pdf.set_fill_color(0, 27, 92)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)

    for _, label, width in _PDF_COLS:
        pdf.cell(width, 7, label, border=0, align="C", fill=True)
    pdf.ln()

    # ── Linhas de dados ───────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "", 7.5)
    fill = False

    for _, row in df.iterrows():
        # Cor alternada nas linhas
        if fill:
            pdf.set_fill_color(240, 245, 253)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(30, 30, 30)

        for col_key, _, width in _PDF_COLS:
            val = row.get(col_key, "")

            if col_key in ("data_integralizacao", "data_vencimento", "data_base"):
                cell_text = pd.Timestamp(val).strftime("%d/%m/%Y") if pd.notna(val) else ""
            elif col_key in ("valor_face", "preco_aquisicao", "vlr_tac"):
                cell_text = _brl(val)
            elif col_key == "tac_pct":
                cell_text = _pct(val)
            else:
                cell_text = str(val) if pd.notna(val) else ""

            # Truncar e sanitizar (Helvetica só suporta latin-1)
            cell_text = cell_text[:32] if len(cell_text) > 32 else cell_text
            cell_text = cell_text.encode("latin-1", errors="replace").decode("latin-1")
            pdf.cell(width, 6, cell_text, border=0, align="L", fill=True)

        pdf.ln()
        fill = not fill

    # Linha de fechamento
    pdf.set_draw_color(200, 215, 235)
    pdf.line(10, pdf.get_y(), 287, pdf.get_y())

    return bytes(pdf.output())


# ── Render principal ──────────────────────────────────────────────────────────

def render_table(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        st.markdown("""
        <div style="background:#f4f7fd; border-radius:8px; padding:20px 24px;
                    border-left:4px solid #001b5c; color:#001b5c; font-size:0.9rem;">
            Nenhum registro encontrado com os filtros aplicados.
        </div>
        """, unsafe_allow_html=True)
        return

    # Contagem
    n = len(df)
    n_str = f"{n:,}".replace(",", ".")
    st.markdown(f"""
    <p style="font-size:0.85rem; color:#555; margin-bottom:10px;">
        Exibindo <strong style="color:#001b5c;">{n_str}</strong> registro{"s" if n != 1 else ""}
    </p>
    """, unsafe_allow_html=True)

    # DataFrame de exibição
    display_cols = [c for c in df.columns if c not in _HIDE_COLS]
    display = df[display_cols].copy()

    for col in ("data_integralizacao", "data_vencimento", "data_pagamento"):
        if col in display.columns and pd.api.types.is_datetime64_any_dtype(display[col]):
            display[col] = display[col].dt.strftime("%d/%m/%Y").where(display[col].notna(), other="")

    for col in ("valor_face", "preco_aquisicao", "vlr_tac", "vlr_pagamento"):
        if col in display.columns:
            display[col] = display[col].apply(_brl)

    if "tac_pct" in display.columns:
        display["tac_pct"] = display["tac_pct"].apply(_pct)

    display = display.rename(columns=_COL_LABELS)

    st.dataframe(display, width="stretch", hide_index=True, height=440)

    # ── Botões de exportação ──────────────────────────────────────────────────
    st.markdown("<div style='margin-top:14px;'>", unsafe_allow_html=True)
    col_xl, col_csv, col_pdf, _ = st.columns([1, 1, 1, 9], gap="small")

    with col_xl:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            display.to_excel(writer, index=False, sheet_name="Carteira CTE")
        buf.seek(0)
        st.download_button(
            label="↓ Excel",
            data=buf,
            file_name="carteira_faz_capital.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="dl_excel",
        )

    with col_csv:
        csv_bytes = display.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="↓ CSV",
            data=csv_bytes,
            file_name="carteira_faz_capital.csv",
            mime="text/csv",
            key="dl_csv",
        )

    with col_pdf:
        pdf_bytes = _generate_pdf(df)
        st.download_button(
            label="↓ PDF",
            data=pdf_bytes,
            file_name="carteira_faz_capital.pdf",
            mime="application/pdf",
            key="dl_pdf",
        )

    st.markdown("</div>", unsafe_allow_html=True)
