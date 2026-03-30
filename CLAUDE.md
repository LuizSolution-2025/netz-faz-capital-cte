# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Dashboard gerencial de carteira de CTE (Certificado de Transporte de Exportação) para o parceiro **Transfast Soluções em Transportes**. Web app Python/Streamlit com autenticação, leitura de Excel e visualizações gerenciais.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app locally
streamlit run app.py

# Generate/reset users file (run once on new environment)
python scripts/create_users.py

# Deploy command (Render.com)
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

## Architecture

```
/
├── app.py                        # Streamlit entrypoint: auth + layout + component composition
├── data/
│   └── Carteira_Transfast.xlsx   # Source data (replaced manually by admin each month)
├── auth/
│   └── users.yaml                # bcrypt-hashed credentials — NOT committed to git
├── components/
│   ├── kpis.py                   # Executive summary cards
│   ├── charts.py                 # Plotly charts (donut, timeline, bar)
│   └── table.py                  # Filterable table with Excel/CSV export
├── utils/
│   └── data_loader.py            # pandas/openpyxl loader with @st.cache_data
└── scripts/
    └── create_users.py           # Generates auth/users.yaml with hashed passwords
```

**Data flow:** `app.py` calls `utils/data_loader.py` → passes DataFrame to `components/` → components render independently. Cache is keyed by file hash; admin can clear it via sidebar button without restarting the app.

## Access Control

Two roles defined in `auth/users.yaml`:

| Role | Sees |
|------|------|
| `admin` | Full dashboard + last-update timestamp + "Recarregar dados" button (clears cache) |
| `viewer` | Dashboard only |

Authentication via `streamlit-authenticator`. Sessions expire after 30 days by default. Password changes require manually editing `users.yaml` via `scripts/create_users.py`.

## Key Implementation Notes

- **Column mapping:** `data_loader.py` must inspect the actual Excel columns before KPIs/charts are finalized (Phase 3.1 in the plan unblocks Phase 4).
- **`auth/users.yaml` is gitignored** — must be created on each new environment by running `scripts/create_users.py`.
- **Cache invalidation** is file-hash-based, not time-based. Admin button calls `st.cache_data.clear()`.
- **Deploy target:** Render.com free tier (app sleeps after 15 min inactivity, ~30s wake-up). Deploy is git-push triggered.

## Spec and Plan

- Design spec: `docs/superpowers/specs/2026-03-26-transfast-dashboard-design.md`
- Implementation plan (with task checklist): `docs/superpowers/plans/2026-03-26-transfast-dashboard-plan.md`
