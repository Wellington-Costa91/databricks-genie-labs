# Pré-requisitos

## Workspace

- Workspace Databricks com **Unity Catalog** e **Genie Agents** disponível no menu lateral.
- Um **SQL warehouse** Pro ou Serverless para os agentes.
- Para o setup: **serverless** ou cluster com Unity Catalog (modo de acesso *Standard* ou *Dedicated*, DBR 15.4 LTS ou superior).
- Lab 2: **Genie One** habilitado pelo admin, usado só para a pergunta de validação ([Enable Genie One](https://docs.databricks.com/aws/en/genie-one/enable-genie-one)).
- Lab 2: um **domínio** da área no Discover, criado por um curador (*MANAGE DISCOVER*), com *MANAGE PAGES* para a turma ([Domains](https://docs.databricks.com/aws/en/uc-semantics/domains), [Pages](https://docs.databricks.com/aws/en/uc-semantics/pages)).

## Por participante

| Para | Precisa de |
|---|---|
| Rodar o setup | `USE CATALOG` + `CREATE SCHEMA` no catálogo, **ou** `USE SCHEMA` + `CREATE TABLE` em um schema já criado |
| Criar o agente | Entitlement *Databricks SQL access* e `CAN USE` no SQL warehouse |
| Lab 2 · Pages | Criar rascunho no domínio (a turma não publica; publicar exige *MANAGE PAGES*) |
| Usar um agente compartilhado | `CAN RUN` no agente, `SELECT` nas tabelas e o entitlement de consumo ou de SQL |

Referência: [Share a Genie Agent](https://docs.databricks.com/aws/en/genie-agents/set-up) e [Genie Agents](https://docs.databricks.com/aws/en/genie-agents/).

## Sugestão para turmas

- O admin cria um schema compartilhado (padrão `genie_lab`) e concede `USE SCHEMA` + `CREATE TABLE` a um grupo da turma.
  Como as tabelas têm o sufixo de cada usuário, todos usam o mesmo schema sem conflito.

## Custos

- O setup cria tabelas pequenas (cerca de 4 mil linhas no total).
- Conforme a [página de preços do Genie](https://www.databricks.com/product/pricing/genie), o uso gratuito vale só para o LLM do Genie; o compute (ex.: SQL Serverless) é cobrado à parte. Confira as condições vigentes antes do workshop.
