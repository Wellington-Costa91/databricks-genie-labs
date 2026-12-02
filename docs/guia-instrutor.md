# Guia do instrutor

## Antes do workshop

**Uma semana antes**
- Confirme com o cliente: workspace, catálogo e schema da turma, SQL warehouse, grupo da turma, se o Genie One está habilitado e quem cria o domínio da área no Discover.
- Peça os acessos da [lista de pré-requisitos](pre-requisitos.md) para o grupo.
- Valores padrão já preenchidos no setup e nos labs: catálogo `ntag_hackthon_2026`, SQL warehouse `7be2fe903af77b8c` e domínio do Lab 2 `workshop-databricks`. Em outro ambiente, troque nos campos do topo.

**Na véspera**
- Rode `setup/00-setup-dados.py` com um usuário de teste do cliente (não admin) para validar as permissões.
- Opcional: rode o setup com o campo **3. Criar agente gabarito = sim**. Ele cria um agente já curado com as suas tabelas, útil como plano B.
- Rode o Lab 1 uma vez de ponta a ponta e confira se o benchmark falha na V0 (0 de 1) e passa depois dos três ajustes (1 de 1).
- **Camada semântica (Lab 2):** peça a um curador que crie o **domínio** da área em *Discover › Create › Create domain* (ex.: *Operação de transporte*).
  Em contas com muitos domínios pode faltar cota de *tag policies*; nesse caso use um domínio existente ou um subdomínio.
- **Checagem do Lab 2 (no setup):** rode o setup com o usuário de teste e o campo **7. Domínio** = o domínio da turma. A tabela final mostra ✅/⚠️/❌ para o domínio e a criação de Page (rascunho criado e apagado), com a correção de cada item. Os itens de metric view, certificação e Wiki não são usados no Lab 2 atual. Genie One fica como ⚠️ (conferir na UI).
- **Publique um conjunto das 3 Pages (as do instrutor)** antes da aula: as da turma ficam em Draft, e a Genie Ontology só cita Pages publicadas. É com a sua que você mostra o "depois" se o da turma não citar.
- Rode o Lab 2 uma vez de ponta a ponta e confira a pergunta de validação no Genie One (antes e depois).

## Tempo sugerido do Lab 1 (cerca de 15 minutos)

| Etapa | Minutos |
|---|---|
| 0 · Setup | 3 |
| 1 · Criar a V0 | 2 |
| 2 · Benchmark (1 pergunta, 1ª rodada) | 3 |
| 3 · Três ajustes (Resources, Example, Instruction) | 3 |
| 4 · Benchmark de novo (2ª rodada) | 2 |

## Pontos de atenção na demo

- Em **New**, use *Select tables manually*. Descrever o agente dispara o setup guiado do Genie Code, que faz a curadoria sozinho e estraga o "antes e depois".
- Na V0, **não aceite** a descrição sugerida pelo Genie.
- A avaliação do benchmark leva cerca de 1 minuto. Use esse tempo para explicar o *Judge analysis*.
- Mudanças de curadoria podem levar alguns minutos para refletir nas respostas.
- Em pergunta que combina jargão e regra de cálculo (ex.: "polo Jandaia" + "sobrecarga"), o modo Chat nem sempre aplica o filtro de jargão. A pergunta do Lab 1 combina os dois: por isso o lab roda o benchmark no modo **Agent**.

## Lab 2 (cerca de 10 minutos)

| Etapa | Minutos |
|---|---|
| 0 · Genie One, antes | 2 |
| 1 · Três Pages, em Draft | 6 |
| 2 · Genie One, depois | 2 |

- **Etapa 0 é o gancho:** sem a Page “Polo Jandaia”, o Genie One encontra o agente mas não confia no jargão e pede confirmação. Depois das Pages, responde e cita **Genie Ontology (2)**.
- Pages só entram na Genie Ontology quando **publicadas**. Mudanças podem levar alguns minutos para refletir.
- O Genie One lê conversas anteriores do mesmo usuário: use sempre uma **conversa nova** em cada pergunta de validação.
- Pages são da **conta**: peça que cada participante coloque o próprio sufixo no nome. A turma cria em **Draft** (rascunho); só o instrutor publica.
- Números do lab dependem da data em que o setup rodou (as medições são relativas a hoje).

## Limpeza

- Cada participante: rode o setup com **5. Apagar as minhas tabelas = sim** (remove as próprias tabelas e o gabarito), apague o agente em *Genie Agents* e as suas Pages em *Discover › Pages*.
- Admin: `DROP SCHEMA <catalogo>.genie_lab CASCADE` ao final.
