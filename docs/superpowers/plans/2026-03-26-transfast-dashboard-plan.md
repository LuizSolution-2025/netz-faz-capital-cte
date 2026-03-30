# Plano de Implementação — Dashboard Gerencial Transfast (CTE)

**Data:** 2026-03-26
**Spec de referência:** `docs/superpowers/specs/2026-03-26-transfast-dashboard-design.md`
**Stack:** Python + Streamlit

---

## Fase 1 — Setup do Projeto

- [ ] 1.1 Criar `requirements.txt` com todas as dependências (`streamlit`, `pandas`, `openpyxl`, `plotly`, `streamlit-authenticator`, `PyYAML`)
- [ ] 1.2 Criar estrutura de pastas: `auth/`, `components/`, `utils/`
- [ ] 1.3 Criar `.gitignore` (ignorar `auth/users.yaml`, `.env`, `__pycache__`)
- [ ] 1.4 Criar `README.md` com instruções de instalação e execução local

---

## Fase 2 — Autenticação

- [ ] 2.1 Criar script `scripts/create_users.py` para gerar `auth/users.yaml` com senhas hasheadas (bcrypt)
- [ ] 2.2 Definir usuários iniciais: `admin` e `viewer`
- [ ] 2.3 Implementar tela de login em `app.py` usando `streamlit-authenticator`
- [ ] 2.4 Implementar logout no sidebar
- [ ] 2.5 Implementar controle de acesso: exibir elementos exclusivos do admin condicionalmente

---

## Fase 3 — Camada de Dados

- [ ] 3.1 Inspecionar colunas e estrutura real do `Carteira_Transfast.xlsx`
- [ ] 3.2 Implementar `utils/data_loader.py`:
  - Leitura do Excel com `pandas`
  - Cache com `@st.cache_data` invalidado por hash do arquivo
  - Normalização de colunas (nomes, tipos, datas, valores monetários)
  - Remoção de linhas vazias/inválidas
- [ ] 3.3 Adicionar botão "Recarregar dados" no sidebar (só admin) que chama `st.cache_data.clear()`

---

## Fase 4 — Componentes do Dashboard

- [ ] 4.1 Implementar `components/kpis.py`:
  - Card: Total de CTEs
  - Card: Valor total (R$)
  - Card: CTEs por status
  - Card: Período de referência dos dados
- [ ] 4.2 Implementar `components/charts.py`:
  - Donut chart: distribuição por status
  - Linha do tempo: evolução mensal do valor da carteira
  - Barras horizontais: top clientes/rotas por volume
- [ ] 4.3 Implementar `components/table.py`:
  - Tabela completa com todos os CTEs
  - Filtros no sidebar: período, status, cliente
  - Botão de download (Excel/CSV)

---

## Fase 5 — Integração e `app.py`

- [ ] 5.1 Montar `app.py` integrando autenticação + data loader + componentes
- [ ] 5.2 Configurar layout (wide mode, título, favicon)
- [ ] 5.3 Exibir data de última modificação do arquivo Excel (só admin)
- [ ] 5.4 Testar fluxo completo: login → dashboard → logout para cada perfil

---

## Fase 6 — Deploy no Render.com

- [ ] 6.1 Criar repositório Git e subir código (sem `auth/users.yaml` — criar no servidor)
- [ ] 6.2 Criar conta no Render.com e conectar repositório
- [ ] 6.3 Configurar serviço Web: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
- [ ] 6.4 Criar `auth/users.yaml` diretamente no servidor via SSH/shell do Render
- [ ] 6.5 Validar acesso com usuário admin e viewer na URL de produção

---

## Dependências entre fases

```
Fase 1 → Fase 2 → Fase 3 → Fase 4 → Fase 5 → Fase 6
                     ↑
              (inspecionar Excel)
```

Fase 3.1 (inspeção do Excel) desbloqueia os KPIs e gráficos corretos nas Fases 4.1 e 4.2.

---

## Critérios de Aceite

- [ ] Login funciona com admin e viewer
- [ ] Viewer não vê botão "Recarregar dados" nem data de atualização
- [ ] Dashboard carrega sem erros com o arquivo atual
- [ ] Filtros funcionam corretamente na tabela
- [ ] Download de Excel/CSV gera arquivo válido
- [ ] App acessível via URL pública no Render.com
