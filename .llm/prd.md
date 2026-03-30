## Relatório Transfast 2

Dashboard gerencial de carteira de CTE (Certificado de Transporte de Exportação) para apresentação ao parceiro **Transfast Soluções em Transportes**.

---

### Objetivo

Disponibilizar um dashboard web com controle de acesso, onde gestores visualizam indicadores e detalhes da carteira de CTE atualizada mensalmente.

---

### Plataforma

- **Tecnologia:** Python + Streamlit (web app)
- **Hospedagem:** Render.com (free tier)
- **Deploy:** automático via Git (GitHub/GitLab)

---

### Controle de Acesso

Autenticação por login e senha com dois perfis:

| Perfil   | Permissões |
|----------|-----------|
| `admin`  | Dashboard completo + botão "Recarregar dados" + data da última atualização |
| `viewer` | Dashboard apenas (somente leitura) |

- Senhas armazenadas com hash bcrypt em `auth/users.yaml`
- Sessão expira após 30 dias de inatividade
- Redefinição de senha feita manualmente pelo admin

---

### Base de Dados

- Arquivo: `data/Carteira_Transfast.xlsx`
- Atualização: mensal, por substituição manual do arquivo no servidor
- O admin recarrega o cache pelo botão "Recarregar dados" no app, sem precisar reiniciar

---

### Dashboard

**Bloco 1 — Resumo Executivo (KPIs):**
- Total de CTEs na carteira
- Valor total (R$)
- CTEs por status (aberto / encerrado / em trânsito)
- Período de referência dos dados

**Bloco 2 — Gráficos:**
- Donut chart: distribuição por status
- Linha do tempo: evolução mensal do valor da carteira
- Barras horizontais: top clientes/rotas por volume

**Bloco 3 — Tabela Detalhada:**
- Todos os CTEs com colunas relevantes
- Filtros no sidebar: período, status, cliente
- Exportação para Excel/CSV

---

### Estrutura de Arquivos

```
/
├── app.py
├── requirements.txt
├── data/
│   └── Carteira_Transfast.xlsx
├── auth/
│   └── users.yaml
├── components/
│   ├── kpis.py
│   ├── charts.py
│   └── table.py
└── utils/
    └── data_loader.py
```

---

### Fora do Escopo (v1)

- Upload de arquivo via interface web
- Notificações automáticas de atualização
- Integração com ERP/TMS
- Múltiplos parceiros/empresas
- Recuperação automática de senha

---

### Documentos Relacionados

- Spec detalhado: `docs/superpowers/specs/2026-03-26-transfast-dashboard-design.md`
- Plano de implementação: `docs/superpowers/plans/2026-03-26-transfast-dashboard-plan.md`
