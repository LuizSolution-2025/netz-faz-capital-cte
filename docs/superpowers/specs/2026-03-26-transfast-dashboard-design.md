# Design Spec — Dashboard Gerencial Transfast (CTE)

**Data:** 2026-03-26
**Projeto:** Relatório Transfast 2
**Stack:** Streamlit (Python)
**Status:** Aprovado

---

## Visão Geral

Dashboard gerencial de carteira de CTE (Certificado de Transporte de Exportação) para apresentação ao parceiro **Transfast Soluções em Transportes**. Web app com autenticação, atualização mensal de dados via arquivo Excel e visualizações gerenciais.

---

## 1. Arquitetura Geral

```
/
├── app.py                        # entrypoint Streamlit
├── data/
│   └── Carteira_Transfast.xlsx   # arquivo de dados (atualizado manualmente)
├── auth/
│   └── users.yaml                # credenciais criptografadas (admin + viewer)
├── components/
│   ├── kpis.py                   # cards de resumo executivo
│   ├── charts.py                 # gráficos Plotly
│   └── table.py                  # tabela filtrável
└── utils/
    └── data_loader.py            # leitura e tratamento do Excel
```

**Fluxo principal:**
1. Usuário acessa a URL → tela de login
2. Após autenticação → dashboard carrega o Excel da pasta `/data`
3. Admin vê dashboard + informação de última atualização + botão "Recarregar dados"
4. Viewer vê apenas o dashboard

---

## 2. Autenticação e Controle de Acesso

**Biblioteca:** `streamlit-authenticator`

| Perfil   | Permissões |
|----------|-----------|
| `admin`  | Dashboard completo + data da última atualização + botão recarregar cache + gerenciamento de usuários via `users.yaml` |
| `viewer` | Dashboard apenas (sem acesso a configurações) |

**Detalhes:**
- Senhas armazenadas com hash bcrypt em `auth/users.yaml` — nunca em texto puro
- Sessão expira após período configurável (padrão: 30 dias)
- Logout disponível no sidebar
- Redefinição de senha feita manualmente pelo admin via script utilitário
- Escopo inicial: 2-3 usuários

---

## 3. Camada de Dados

**Leitura:**
- `utils/data_loader.py` usa `pandas` + `openpyxl` para ler `Carteira_Transfast.xlsx`
- Cache com `@st.cache_data` invalidado por hash do arquivo (sem reler desnecessariamente)

**Tratamento:**
- Normalização de nomes de colunas
- Conversão de tipos (datas, valores monetários para float)
- Remoção de linhas vazias/inválidas

**Atualização mensal:**
- Admin substitui `data/Carteira_Transfast.xlsx` diretamente no servidor
- Botão **"Recarregar dados"** no sidebar (só admin) limpa o cache sem reiniciar o app

**Nota:** Mapeamento exato de colunas e KPIs será definido na implementação após inspeção do arquivo real.

---

## 4. Dashboard

### Bloco 1 — Resumo Executivo (KPIs)
Cards no topo da página:
- Total de CTEs na carteira
- Valor total (R$)
- Distribuição por status (aberto / encerrado / em trânsito)
- Período de referência dos dados

### Bloco 2 — Gráficos (Plotly)
- Distribuição por status (donut chart)
- Evolução mensal do valor da carteira (linha do tempo)
- Top clientes/rotas por volume (barras horizontais)

### Bloco 3 — Tabela Detalhada
- Tabela completa com todos os CTEs
- Filtros no sidebar: período, status, cliente
- Botão de exportação para Excel/CSV

---

## 5. Deploy e Infraestrutura

**Plataforma recomendada:** Render.com (free tier)
- Integração com Git (GitHub/GitLab) — deploy automático a cada push
- App "dorme" após 15 min de inatividade, acorda em ~30s
- Adequado para uso mensal com 2-3 usuários

**Atualização de dados:**
1. Admin acessa servidor via SSH ou painel do Render
2. Substitui `data/Carteira_Transfast.xlsx`
3. Clica em "Recarregar dados" no app

**Evolução futura (fora do escopo atual):** upload de arquivo pelo próprio app (interface web para admin).

**Dependências Python:**
```
streamlit
pandas
openpyxl
plotly
streamlit-authenticator
PyYAML
```

---

## 6. Fora do Escopo

- Upload de arquivo via interface web (pode ser adicionado depois)
- Notificações automáticas de atualização
- Integração com ERP/TMS
- Múltiplas empresas/parceiros
- "Esqueci minha senha" automático
