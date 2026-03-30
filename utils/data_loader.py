"""
Carrega e normaliza a carteira de CTE do arquivo Excel.
Cache invalidado automaticamente quando o arquivo for modificado.
"""

import os
import pandas as pd
import streamlit as st

DATA_PATH = "data/Carteira_Transfast.xlsx"

# Mapeamento posicional → nome normalizado (robusto contra encoding do Excel)
_COL_MAP = {
    0:  "cedente",
    1:  "cnpj_cedente",
    2:  "devedor",
    3:  "cnpj_devedor",
    4:  "contrato_nf",
    5:  "data_integralizacao",
    6:  "data_vencimento",
    7:  "data_pagamento",
    8:  "aging",
    9:  "valor_face",
    10: "preco_aquisicao",
    11: "vlr_pagamento",
    12: "status",
    13: "tac_pct",
    14: "vlr_tac",
}


@st.cache_data
def _load_excel(mtime: float) -> pd.DataFrame:
    """Carrega e limpa o Excel. Cache invalidado por mtime do arquivo."""
    df = pd.read_excel(DATA_PATH, engine="openpyxl")

    # Renomear colunas posicionalmente (evita problemas de encoding)
    new_names = []
    for i, _ in enumerate(df.columns):
        name = _COL_MAP.get(i)
        if name is None:
            new_names.append(f"_drop_{i}")
        else:
            new_names.append(name)
    df.columns = new_names

    # Remover colunas marcadas para descarte
    drop_cols = [c for c in df.columns if c.startswith("_drop_")]
    df = df.drop(columns=drop_cols)

    # Remover linhas completamente vazias
    df = df.dropna(how="all").reset_index(drop=True)

    # Limpar espaços em campos de texto
    for col in ("cedente", "devedor", "cnpj_cedente", "cnpj_devedor", "status"):
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Normalizar cedente (duas grafias no arquivo original)
    df["cedente"] = df["cedente"].str.upper().str.replace(r"\s+", " ", regex=True)

    # Garantir tipos corretos — datas
    for col in ("data_integralizacao", "data_vencimento", "data_pagamento"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)

    # Numéricos simples
    for col in ("valor_face", "preco_aquisicao", "tac_pct", "vlr_tac", "aging"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # vlr_pagamento pode vir como string BRL ("2.700,00") — converter
    if "vlr_pagamento" in df.columns:
        df["vlr_pagamento"] = (
            df["vlr_pagamento"]
            .astype(str)
            .str.replace(r"\.", "", regex=True)   # remove separador de milhar
            .str.replace(",", ".", regex=False)   # troca decimal
            .pipe(pd.to_numeric, errors="coerce")
        )

    return df


def load_data() -> tuple[pd.DataFrame | None, float | None]:
    """
    Carrega a carteira.
    Retorna (DataFrame, timestamp_ultima_modificacao).
    Se o arquivo não existir, retorna (None, None).
    """
    if not os.path.exists(DATA_PATH):
        return None, None

    try:
        mtime = os.path.getmtime(DATA_PATH)
        df = _load_excel(mtime)
        return df, mtime
    except Exception as exc:
        st.error(f"Erro ao carregar `{DATA_PATH}`: {exc}")
        return None, None
