# Guia do instrutor

## Antes do workshop

**Uma semana antes**
- Confirme com o cliente: workspace, catálogo e schema da turma, SQL warehouse, grupo da turma, se o Genie One está habilitado, se os Wikis (Beta) estão habilitados e quem cria o domínio da área no Discover.
- Peça os acessos da [lista de pré-requisitos](pre-requisitos.md) para o grupo.
- Valores padrão já preenchidos no setup e nos labs: catálogo `ntag_hackthon_2026`, SQL warehouse `7be2fe903af77b8c` e domínio do Lab 2 `workshop-databricks`. Em outro ambiente, troque nos campos do topo.

**Na véspera**
- Rode `setup/00-setup-dados.py` com um usuário de teste do cliente (não admin) para validar as permissões.
- Opcional: rode o setup com o campo **3. Criar agente gabarito = sim**. Ele cria um agente já curado com as suas tabelas, útil como plano B.
- Rode o Lab 1 uma vez de ponta a ponta e confira se a 1ª rodada do benchmark falha e a 2ª passa.
- **Camada semântica (Lab 2):** peça a um curador que crie o **domínio** da área em *Discover › Create › Create domain* (ex.: *Operação de transporte*).
  Em contas com muitos domínios pode faltar cota de *tag policies*; nesse caso use um domínio existente ou um subdomínio.
- **Checagem do Lab 2 (no setup):** rode o setup com o usuário de teste e o campo **7. Domínio** = o domínio da turma. A tabela final mostra ✅/⚠️/❌ para metric view, certificação, domínio, Page (rascunho criado e apagado) e Wiki, com a correção de cada item. Genie One fica como ⚠️ (conferir na UI). O agente do Lab 1 não recebe a metric view no Lab 2.
- Plano B do Lab 2: campo **6 = sim** cria a metric view `mv_operacao_transporte_<sufixo>` pronta e certificada (mesmo YAML do tutorial); com o campo **3 = sim**, ela entra também no agente gabarito.
- Rode o Lab 2 uma vez de ponta a ponta e confira a pergunta de validação no Genie One (antes e depois).

## Tempo sugerido do Lab 1 (cerca de 20 minutos)

| Etapa | Minutos |
|---|---|
| 0 · Setup | 3 |
| 1 · Criar a V0 | 3 |
| 2 · Benchmark (1ª rodada) | 5 |
| 3 · Knowledge Store | 4 |
| 4 · Exemplos, instruções e 2ª rodada | 4 |

## Pontos de atenção na demo

- Em **New**, use *Select tables manually*. Descrever o agente dispara o setup guiado do Genie Code, que faz a curadoria sozinho e estraga o "antes e depois".
- Na V0, **não aceite** a descrição sugerida pelo Genie.
- A avaliação do benchmark leva cerca de 1 minuto. Use esse tempo para explicar o *Judge analysis*.
- Mudanças de curadoria podem levar alguns minutos para refletir nas respostas.
- Em pergunta que combina jargão e regra de cálculo (ex.: "polo Jandaia" + "sobrecarga"), o modo Chat nem sempre aplica o filtro de jargão. Para a demo ao vivo, prefira perguntas com um conceito por vez.

## Lab 2 (cerca de 25 minutos)

| Etapa | Minutos |
|---|---|
| 0 · Genie One, antes | 2 |
| 1 · Metric view | 8 |
| 2 · Certificar | 1 |
| 3 · Três Pages | 7 |
| 4 · Wiki (opcional; demo do instrutor) | 2 |
| 5 · Genie One, depois | 2 |

- **Etapa 0 é o gancho:** sem a Page “Polo Jandaia”, o Genie One encontra o agente mas não confia no jargão e pede confirmação. Depois das Pages, responde e cita **Genie Ontology (2)**.
- Pages só entram na Genie Ontology quando **publicadas**. Mudanças podem levar alguns minutos para refletir.
- O Genie One lê conversas anteriores do mesmo usuário: use sempre uma **conversa nova** em cada pergunta de validação.
- Pages são da **conta**: peça que cada participante coloque o próprio sufixo no nome. Se preferir menos duplicação, o instrutor publica um conjunto e a turma cria em rascunho.
- No editor da metric view, colar o YAML no modo `< >` é o caminho mais rápido; mostre também o modo UI (medidas e campos) e o atalho do Genie Code (*Add a fact table*).
- Wiki: se o recurso não estiver habilitado, mostre só o print do tutorial. O botão **Create wiki** fica na aba *Overview* da tabela (ou em *⋮*).
- Números do lab dependem da data em que o setup rodou (as medições são relativas a hoje).

## Limpeza

- Cada participante: rode o setup com **5. Apagar as minhas tabelas = sim** (remove as próprias tabelas, a metric view e o gabarito), apague o agente em *Genie Agents* e as suas Pages em *Discover › Pages*.
- Admin: `DROP SCHEMA <catalogo>.genie_lab CASCADE` ao final.
