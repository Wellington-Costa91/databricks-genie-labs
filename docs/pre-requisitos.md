# Pré-requisitos

## Workspace

- Workspace Databricks com **Unity Catalog** e **Genie Agents** disponível no menu lateral.
- Um **SQL warehouse** Pro ou Serverless para os agentes.
- Para o setup: **serverless** ou cluster com Unity Catalog (modo de acesso *Standard* ou *Dedicated*, DBR 15.4 LTS ou superior).
- Lab 2: **Genie One** habilitado pelo admin, usado só para a pergunta de validação ([Enable Genie One](https://docs.databricks.com/aws/en/genie-one/enable-genie-one)).
- Lab 2: um **domínio** da área no Discover, criado por um curador (*MANAGE DISCOVER*), com *MANAGE PAGES* para a turma ([Domains](https://docs.databricks.com/aws/en/uc-semantics/domains), [Pages](https://docs.databricks.com/aws/en/uc-semantics/pages)).
- Lab 2, etapa opcional: **Wikis** (Beta) habilitados pelo admin da conta em *Previews* ([Wikis](https://docs.databricks.com/aws/en/uc-semantics/wikis)).

## Por participante

| Para | Precisa de |
|---|---|
| Rodar o setup | `USE CATALOG` + `CREATE SCHEMA` no catálogo, **ou** `USE SCHEMA` + `CREATE TABLE` em um schema já criado |
| Criar o agente | Entitlement *Databricks SQL access* e `CAN USE` no SQL warehouse |
| Benchmark | `CAN EDIT` no agente (quem cria já tem `CAN MANAGE`) |
| Lab 2 · metric view | `SELECT` nas tabelas de origem, `USE SCHEMA` + `CREATE TABLE` no schema; SQL warehouse ou DBR 17.3+ (o YAML usa `display_name`, `synonyms` e `format`) ([Metric views](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [disponibilidade por versão](https://docs.databricks.com/aws/en/uc-semantics/metric-views/feature-availability)) |
| Lab 2 · certificar | `ASSIGN` na tag de sistema `system.certification_status` + ser dono do objeto ou ter `APPLY TAG` ([Certify](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data)) |
| Lab 2 · Pages | *MANAGE PAGES* no domínio para publicar (rascunho qualquer usuário cria) |
| Lab 2 · Wiki | Ser dono da tabela ou ter `MANAGE` |
| Usar um agente compartilhado | `CAN RUN` no agente, `SELECT` nas tabelas e o entitlement de consumo ou de SQL |

Referência: [Share a Genie Agent](https://docs.databricks.com/aws/en/genie-agents/set-up) e [Genie Agents](https://docs.databricks.com/aws/en/genie-agents/).

## Sugestão para turmas

- O admin cria um schema compartilhado (padrão `genie_lab`) e concede `USE SCHEMA` + `CREATE TABLE` a um grupo da turma.
  Como as tabelas têm o sufixo de cada usuário, todos usam o mesmo schema sem conflito.

## Custos

- O setup cria tabelas pequenas (cerca de 4 mil linhas no total).
- Conforme a [página de preços do Genie](https://www.databricks.com/product/pricing/genie), o uso gratuito vale só para o LLM do Genie; o compute (ex.: SQL Serverless) é cobrado à parte. Confira as condições vigentes antes do workshop.
