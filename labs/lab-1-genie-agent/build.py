"""Gera o tutorial do Lab 1 (Genie Agent) em dois formatos a partir da mesma fonte:
- lab-1-genie-agent.ipynb  (renderiza no GitHub e importa no Databricks; imagens como attachments)
- lab-1-genie-agent.html   (autocontido: CSS/JS inline, imagens em data URI, sumário e botão copiar)

Uso: python3 build.py   (lê os prints de ./img e grava os dois arquivos nesta pasta)
"""
import base64, html, json, os, re, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, "img")
TITULO = "Lab 1 · Genie Agent: do V0 ao especialista"
SUB = "Workshop Genie · dados fictícios de transporte de gás · ~20 minutos"

# --------------------------------------------------------------------------- trechos copiáveis
# <catalogo> e <sufixo> são trocados pelos valores de cada participante (o notebook gera pronto).
T = lambda t: f"<catalogo>.<schema>.{t}_<sufixo>"
t = lambda t: f"{t}_<sufixo>"

BENCH = [
    ("Quais city gates estão em sobrecarga?",
     "Sobrecarga = utilização média diária dos últimos 7 dias com medição acima de 90% da capacidade contratada; só pontos ativos.",
     f"""SELECT p.nome_ponto,
ROUND(SUM(m.volume_mil_m3) / COUNT(DISTINCT m.data_medicao) / p.capacidade_contratada_mil_m3_dia * 100, 1) AS utilizacao_pct
FROM {T('medicao_diaria')} m
JOIN {T('pontos_entrega')} p ON m.ponto_entrega_id = p.ponto_entrega_id
WHERE p.status_ponto = 'ATIVO'
AND m.data_medicao > (SELECT MAX(data_medicao) FROM {T('medicao_diaria')}) - INTERVAL 7 DAYS
GROUP BY p.nome_ponto, p.capacidade_contratada_mil_m3_dia
HAVING SUM(m.volume_mil_m3) / COUNT(DISTINCT m.data_medicao) / p.capacidade_contratada_mil_m3_dia > 0.9
ORDER BY utilizacao_pct DESC"""),
    ("Qual a capacidade total contratada dos pontos ativos do polo Jandaia, em MMm³/dia?",
     "Polo Jandaia é o nome interno da Malha Nordeste (malha = 'Malha Nordeste').",
     f"""SELECT ROUND(SUM(capacidade_contratada_mil_m3_dia) / 1000, 2) AS capacidade_mmm3_dia
FROM {T('pontos_entrega')}
WHERE status_ponto = 'ATIVO' AND malha = 'Malha Nordeste'"""),
    ("Qual a disponibilidade operacional de cada malha no último trimestre?",
     "Disponibilidade = 1 - horas de ocorrência / (pontos ativos x 24 h x 90 dias), por malha, em %.",
     f"""SELECT p.malha,
ROUND(100 * (1 - COALESCE(SUM(o.duracao_horas), 0) / (COUNT(DISTINCT p.ponto_entrega_id) * 24 * 90)), 2) AS disponibilidade_pct
FROM {T('pontos_entrega')} p
LEFT JOIN {T('ocorrencias_operacionais')} o ON o.ponto_entrega_id = p.ponto_entrega_id AND o.data_inicio >= current_date() - INTERVAL 90 DAYS
WHERE p.status_ponto = 'ATIVO'
GROUP BY p.malha
ORDER BY p.malha"""),
]

MEDIDA = {"Name": "volume transportado (MMm³)",
          "Code": f"SUM({t('medicao_diaria')}.volume_mil_m3) / 1000",
          "Synonyms": "volume transportado, volume entregue, MMm³",
          "Instructions": "Volume total entregue em milhões de m³. A coluna volume_mil_m3 está em mil m³, por isso divide por 1000."}
FILTRO = {"Name": "polo Jandaia",
          "Code": f"{t('pontos_entrega')}.malha = 'Malha Nordeste'",
          "Synonyms": "polo Jandaia, Jandaia, regional Jandaia",
          "Instructions": "Polo Jandaia é o nome interno da Malha Nordeste."}

EXEMPLOS = [
    ("Qual o volume médio diário por ponto de entrega em um estado nos últimos 30 dias?",
     f"""SELECT p.nome_ponto,
ROUND(SUM(m.volume_mil_m3) / 1000 / COUNT(DISTINCT m.data_medicao), 2) AS volume_medio_mmm3_dia
FROM {t('medicao_diaria')} m
JOIN {t('pontos_entrega')} p ON m.ponto_entrega_id = p.ponto_entrega_id
WHERE p.uf = :uf
AND p.status_ponto = 'ATIVO'
AND m.data_medicao > (SELECT MAX(data_medicao) FROM {t('medicao_diaria')}) - INTERVAL 30 DAYS
GROUP BY p.nome_ponto
ORDER BY volume_medio_mmm3_dia DESC""",
     "Use quando a pergunta pedir volume por ponto de entrega ou city gate de um estado específico."),
    ("Quais pontos de entrega estão em sobrecarga?",
     f"""SELECT p.nome_ponto,
ROUND(SUM(m.volume_mil_m3) / COUNT(DISTINCT m.data_medicao) / p.capacidade_contratada_mil_m3_dia * 100, 1) AS utilizacao_pct
FROM {t('medicao_diaria')} m
JOIN {t('pontos_entrega')} p ON m.ponto_entrega_id = p.ponto_entrega_id
WHERE p.status_ponto = 'ATIVO'
AND m.data_medicao > (SELECT MAX(data_medicao) FROM {t('medicao_diaria')}) - INTERVAL 7 DAYS
GROUP BY p.nome_ponto, p.capacidade_contratada_mil_m3_dia
HAVING SUM(m.volume_mil_m3) / COUNT(DISTINCT m.data_medicao) / p.capacidade_contratada_mil_m3_dia > 0.9
ORDER BY utilizacao_pct DESC""",
     "Sobrecarga = utilização média diária dos últimos 7 dias com medição acima de 90% da capacidade contratada. Liste só o nome do ponto e a utilização."),
    ("Qual a disponibilidade operacional de cada malha nos últimos 90 dias?",
     f"""SELECT p.malha,
ROUND(100 * (1 - COALESCE(SUM(o.duracao_horas), 0) / (COUNT(DISTINCT p.ponto_entrega_id) * 24 * 90)), 2) AS disponibilidade_pct
FROM {t('pontos_entrega')} p
LEFT JOIN {t('ocorrencias_operacionais')} o ON o.ponto_entrega_id = p.ponto_entrega_id AND o.data_inicio >= current_date() - INTERVAL 90 DAYS
WHERE p.status_ponto = 'ATIVO'
GROUP BY p.malha
ORDER BY p.malha""",
     "Disponibilidade operacional = 1 - horas de ocorrência / (pontos ativos x 24 h x 90 dias), por malha, em %. Último trimestre = últimos 90 dias a partir de hoje."),
]

INSTRUCOES = """Você apoia a área de operação de transporte de gás natural. Responda em português do Brasil.
- Volumes estão em mil m³ na medição diária. Ao falar de volume transportado, apresente em MMm³/dia: soma de volume_mil_m3 / 1000 / número de dias.
- "Última semana" = os 7 últimos dias com medição; "último mês" = os 30 últimos dias com medição.
- Utilização da capacidade = volume médio diário do ponto / capacidade_contratada_mil_m3_dia.
- Considere só pontos com status_ponto = 'ATIVO', a não ser que a pergunta peça outro status."""

# --------------------------------------------------------------------------- conteúdo
# Cada bloco: ("md", texto) | ("img", arquivo, legenda) | ("code", linguagem, código, rótulo)
def campos(d):
    return [("code", "text", v, k) for k, v in d.items()]

# por que cada benchmark falha na V0 e o que o corrige (mostrado junto de cada um)
POR_QUE = [
    "> **Por que falha na V0:** “sobrecarga” é uma regra do negócio que não está nas tabelas: média diária dos últimos 7 dias com medição, "
    "acima de **90%** da capacidade contratada, só pontos ativos. Sem ela, o agente escolhe outro critério (um dia só, o volume total ou outro limite).\n"
    "> **O que corrige:** o **Exemplo 2 · Sobrecarga** da Etapa 4, um exemplo de query com a regra pronta.",
    "> **Por que falha na V0:** “polo Jandaia” é um jargão interno e não aparece em nenhuma coluna. O agente não sabe que é a **Malha Nordeste** "
    "e filtra pelo nome errado ou pede esclarecimento.\n"
    "> **O que corrige:** o **Filtro “polo Jandaia”** da Etapa 3: uma condição com nome (*Examples › Add › Filter*) que traduz o termo para `malha = 'Malha Nordeste'`.",
    "> **Por que falha na V0:** a fórmula da disponibilidade (1 − horas de ocorrência / (pontos ativos × 24 h × 90 dias)) e o significado de "
    "“último trimestre” (90 dias a partir de hoje) não estão nos dados. O agente usa outro período e outra fórmula.\n"
    "> **O que corrige:** o **Exemplo 3 · Disponibilidade** da Etapa 4, um exemplo de query com a fórmula e o período.",
]
CORRIGE = {"Jargão": "Benchmark 2 · Polo Jandaia", 1: "Benchmark 1 · Sobrecarga", 2: "Benchmark 3 · Disponibilidade"}

def meta(objetivo, pronto):
    """Caixa no início de cada etapa: o que fazer e como saber que terminou."""
    return ("md", f"> 🎯 **Objetivo:** {objetivo}\n>\n> ✅ **Pronto quando:** {pronto}")

SECOES = []
def secao(id_, titulo, *blocos):
    SECOES.append((id_, titulo, list(blocos)))

secao("visao", "Visão geral",
  ("md", "O objetivo é sentir, na prática, **por que a curadoria muda a resposta**. O roteiro segue o ciclo de um especialista: "
         "criar uma **V0** só com as tabelas, medir com um **benchmark** (que falha), ajustar o **Knowledge Store** e os **exemplos**, "
         "e medir de novo (que passa)."),
  ("md", "| Etapa | O que fazer | Resultado esperado |\n|---|---|---|\n"
         "| 0 | Rodar o notebook de setup | 4 tabelas com o seu sufixo |\n"
         "| 1 | Criar a V0 (só tabelas) | Agente pronto, sem curadoria |\n"
         "| 2 | Benchmark: 3 perguntas-teste | 1ª rodada falha (0 de 3) |\n"
         "| 3 | Knowledge Store: sinônimo, join, medida e jargão | Contexto de negócio no agente |\n"
         "| 4 | Exemplos e instruções + nova rodada | 2ª rodada passa (3 de 3) |\n"
         ),
  ("md", "> Todos os dados são **fictícios**. Nos trechos de código, troque `<catalogo>` e `<schema>` pelos usados no setup e `<sufixo>` "
         "pelo seu sufixo (a parte do seu e-mail antes do `@`, com `.` e `-` trocados por `_`; ex.: `maria.silva@…` → `maria_silva`). "
         "No notebook, rode a célula **Configuração** (ou *Run all*): cada trecho já aparece pronto, com os seus valores. No HTML, preencha os campos no topo da página."),
)

secao("e0", "Etapa 0 · Preparar os dados (1 clique)",
  meta("criar as 4 tabelas fictícias do lab, com o seu sufixo.", "o setup termina com **“Pronto! Suas tabelas”** e 4 tabelas listadas."),
  ("md", "Abra o notebook **`setup/00-setup-dados`**, confira o catálogo e o schema no topo (padrão: catálogo padrão e `genie_lab`) e clique em **Run all**. "
         "Funciona em serverless e em cluster com Unity Catalog. Ao final aparecem as suas 4 tabelas:"),
  ("code", "text", "\n".join(T(x) for x in ["distribuidoras", "pontos_entrega", "medicao_diaria", "ocorrencias_operacionais"]), "Suas tabelas"),
  ("md", "As tabelas já têm comentários e chaves primárias e estrangeiras no Unity Catalog. Por isso o Genie cria os joins sozinho na etapa 3."),
)

secao("e1", "Etapa 1 · Criar a V0 (só as tabelas)",
  meta("criar o agente **V0**, só com as 4 tabelas e sem nenhum ajuste.",
       "o agente se chama `Operação de transporte de gás · <sufixo>` e não tem instruções nem exemplos."),
  ("md", "**Passo 1 · Novo agente.** No menu lateral, clique em **Genie Agents › New**. Em vez de descrever o agente, clique em **Select tables manually**."),
  ("img", "01a-novo-agente.jpg", "Novo agente: escolher as tabelas manualmente."),
  ("md", "**Passo 2 · Tabelas.** Busque pelo nome do schema (padrão `genie_lab`), marque as **4 tabelas com o seu sufixo** e clique em **Create manually**."),
  ("img", "01b-selecionar-tabelas.jpg", "As 4 tabelas selecionadas e o botão Create manually."),
  ("md", "**Passo 3 · Não aceitar sugestões.** O agente abre com um nome e uma descrição sugeridos pelo Genie. **Não clique em Accept**: a ideia é medir a V0 sem curadoria."),
  ("img", "01c-agente-criado.jpg", "Agente recém-criado, com sugestões do Genie ainda pendentes."),
  ("md", "**Passo 4 · Nome do agente.** Em **About this agent**, clique no lápis, troque o **Name** por este e clique em **Save** (o Lab 2 procura o agente por esse nome):"),
  ("code", "text", "Operação de transporte de gás · <sufixo>", "Nome do agente"),
  ("img", "01d-renomear.jpg", "Editar o nome do agente."),
  ("img", "01e-v0-pronta.jpg", "V0 pronta: só as tabelas, nenhuma instrução."),
)

secao("e2", "Etapa 2 · Benchmark: as perguntas que o agente precisa acertar",
  meta("cadastrar 3 perguntas de teste com a resposta certa e rodar a 1ª avaliação.",
       "a 1ª rodada termina com **0 de 3** acertos (é o esperado: falta conhecimento do negócio)."),
  ("md", "O benchmark é o “gabarito” do agente: perguntas reais com a resposta certa em SQL. As 3 perguntas abaixo foram escolhidas porque "
         "**dependem de conhecimento do negócio** que não está nas tabelas:"),
  ("md", "| Pergunta | O que falta para acertar | Corrigido na |\n|---|---|---|\n"
         "| Sobrecarga | A regra de sobrecarga (exemplo de query) | Etapa 4 |\n"
         "| Polo Jandaia | O jargão interno “polo Jandaia” = Malha Nordeste | Etapa 3 |\n"
         "| Disponibilidade | A fórmula de disponibilidade (exemplo de query) | Etapa 4 |"),
  ("md", "**Passo 1 · Abrir o benchmark.** No topo do agente, abra a aba **Benchmark** e clique em **Add benchmark**."),
  ("img", "02a-benchmark-vazio.jpg", "Aba Benchmark ainda vazia."),
  ("md", "**Passo 2 · Cadastrar as 3 perguntas.** Para cada benchmark abaixo, preencha **Question**, **Evaluation note** e **Ground truth SQL answer**, "
         "clique em **Run** para conferir o resultado do SQL e depois em **Add benchmark**. Repita para os 3."),
  *[blk for i, (q, n, s) in enumerate(BENCH) for blk in [
      ("md", f"### Benchmark {i+1} de 3 · {['Sobrecarga', 'Polo Jandaia', 'Disponibilidade'][i]}"),
      ("md", POR_QUE[i]),
      ("code", "text", q, "Question"), ("code", "text", n, "Evaluation note"), ("code", "sql", s, "Ground truth SQL answer"),
      *([("img", "02b-add-benchmark.jpg", "Benchmark 1 preenchido, com o resultado do SQL (City gate Fortaleza, 94,7%). Clique em Add benchmark.")] if i == 0 else []),
  ]],
  ("img", "02c-benchmarks-lista.jpg", "As 3 perguntas cadastradas; clique em Run all benchmarks."),
  ("md", "**Passo 3 · Rodar.** Clique em **Run all benchmarks**. Na V0, **nenhuma das 3 acerta**. Clique em cada resultado para ver o motivo do erro:"),
  ("img", "02d-benchmark-rodada1.jpg", "1ª rodada: disponibilidade com a lógica errada (período e fórmula diferentes)."),
  ("img", "02e-benchmark-jandaia.jpg", "1ª rodada: o agente não sabe o que é “polo Jandaia”."),
)

secao("e3", "Etapa 3 · Knowledge Store: sinônimo, join, medida e jargão",
  meta("ensinar ao agente o significado dos dados: um sinônimo, uma coluna oculta, os joins, uma medida e o jargão “polo Jandaia”.",
       "a aba **Examples** mostra a medida **volume transportado (MMm³)**, o filtro **polo Jandaia** e 3 joins."),
  ("md", "O Knowledge Store guarda o significado das colunas e as regras reutilizáveis **só deste agente** (não altera o Unity Catalog)."),
  ("md", "**Passo 1 · Sinônimo de coluna.** Clique em **Configure › Resources** e abra a tabela de pontos de entrega (`pontos_entrega_<sufixo>`)."),
  ("img", "03a-resources.jpg", "Resources: as 4 tabelas do agente."),
  ("md", "Na coluna `nome_ponto`, clique no lápis, cole em **Synonyms** e clique em **Save**. O campo aceita vários sinônimos **separados por vírgula**: cole a linha inteira."),
  ("code", "text", "city gate, estação de entrega", "Synonyms"),
  ("img", "03b-sinonimos.jpg", "Sinônimos da coluna nome_ponto."),
  ("md", "**Passo 2 · Ocultar a coluna que atrapalha.** Na mesma tabela, a coluna `observacao_interna` é uma anotação de cadastro que não deve aparecer "
         "em respostas. Em vez de escrever isso nas instruções, **oculte a coluna**: na linha de `observacao_interna`, clique no ícone de **olho** "
         "(ou em **⋮ › Hide**). O agente deixa de enxergá-la, e as instruções ficam só com regras gerais."),
  ("md", "**Passo 3 · Conferir os joins.** Em **Configure › Examples**, confira os 3 joins que o Genie criou sozinho a partir das chaves estrangeiras. Não precisa mudar nada."),
  ("img", "03c-joins.jpg", "Joins criados automaticamente a partir das FKs."),
  ("md", "**Passo 4 · Medida.** Em **Examples**, clique em **Add › Measure**, preencha os 4 campos abaixo e clique em **Save** (em *Synonyms*, cole a linha inteira):"),
  *campos(MEDIDA),
  ("img", "03d-medida.jpg", "Nova medida: volume transportado em MMm³."),
  ("md", "**Passo 5 · Filtro “polo Jandaia”.** Um **Filter** dá nome a uma condição de negócio que o agente reaplica. Aqui, o jargão interno “polo Jandaia” significa `malha = 'Malha Nordeste'`. "
         "Em **Examples**, clique em **Add › Filter**, preencha os 4 campos abaixo e clique em **Save**:"),
  ("md", "> **Corrige o Benchmark 2 · Polo Jandaia.**"),
  *campos(FILTRO),
  ("img", "03e-filtro-jargao.jpg", "Filtro com o jargão interno e seus sinônimos."),
)

secao("e4", "Etapa 4 · Exemplos e instruções, e a nova rodada",
  meta("cadastrar 3 exemplos de query e as instruções gerais; rodar o benchmark de novo.",
       "a 2ª rodada termina com **3 de 3** acertos."),
  ("md", "A **Measure** da Etapa 3 resolve uma métrica de uma expressão só. Sobrecarga e disponibilidade têm **vários passos** "
         "(período, junções e condição sobre o resultado), por isso aqui o tipo certo é o **Example query**, que mostra o cálculo inteiro. Cadastre os 3 exemplos abaixo, **um de cada vez**: em **Examples › Add › Example query**, "
         "preencha os campos, clique em **Save** e só então passe para o próximo."),
  ("md", "**Passo 1 · Três exemplos de query.** Um de cada vez, na ordem abaixo:"),
  *[blk for i, (q, s, g) in enumerate(EXEMPLOS) for blk in [
      ("md", f"### Exemplo {i+1} de 3 · {['Volume por estado (parametrizado)', 'Sobrecarga', 'Disponibilidade'][i]}"),
      *([("md", f"> **Corrige o {CORRIGE[i]}.**")] if i in CORRIGE else []),
      ("code", "text", q, "Question"), ("code", "sql", s, "SQL"),
      *([("md", "O SQL usa o parâmetro `:uf`. Em **Parameters**, o Genie detecta `uf`: informe o valor padrão `BA` e, na engrenagem, "
                "a descrição `Sigla do estado (UF), por exemplo BA, PE ou RJ`.")] if ':uf' in s else []),
      ("code", "text", g, "Usage Guidance"),
      *({0: [("img", "04a-exemplo-parametrizado.jpg", "Exemplo 1: pergunta, SQL com :uf, parâmetro e orientação de uso. Clique em Save.")],
         1: [("img", "04b-exemplo-sobrecarga.jpg", "Exemplo 2: a regra de sobrecarga. Clique em Save.")]}.get(i, [])),
  ]],
  ("md", "Com os 3 exemplos salvos, a aba **Examples** fica assim:"),
  ("img", "04c-lista-exemplos.jpg", "Examples: 3 queries, a medida, o filtro e os 3 joins."),
  ("md", "**Passo 2 · Instruções gerais.** Em **Configure › Instructions**, cole o texto em **General Instructions** e clique em **Save**:"),
  ("code", "text", INSTRUCOES, "General Instructions"),
  ("img", "04d-instrucoes.jpg", "Instruções gerais do agente."),
  ("md", "**Passo 3 · Nova rodada.** Volte à aba **Benchmark** e clique em **Run all benchmarks**. Agora as 3 perguntas acertam:"),
  ("img", "04e-benchmark-rodada2.jpg", "2ª rodada: 100% (3 de 3)."),
  ("md", "**Passo 4 · Testar no chat.** Na aba **Chat**, faça a pergunta abaixo e, na resposta, marque **Yes** em “Is this correct?”:"),
  ("code", "text", "Qual o volume médio diário entregue no polo Jandaia no último mês, em MMm³/dia?", "Pergunta"),
  ("img", "04f-chat-feedback.jpg", "O agente reconhece o polo Jandaia (Malha Nordeste); feedback positivo."),
  ("md", "**Passo 5 · Monitor.** Na aba **Monitor**, as perguntas, os usuários e as avaliações ficam registrados. É ali que se acompanha o uso quando o agente estiver em produção."),
  ("img", "04g-monitor.jpg", "Monitor: perguntas, thumbs up e a avaliação Good."),
)

secao("fim", "O que levar deste lab",
  ("md", "- **Comece pequeno**: V0 com 3 a 5 tabelas bem comentadas e com PK/FK.\n"
         "- **Meça antes de ajustar**: o benchmark mostra onde falta contexto.\n"
         "- **Escolha o tipo de exemplo pelo problema** (*Configure › Examples › Add*): **Filter** para uma condição de negócio com nome (“polo Jandaia”, “pontos ativos”), "
         "**Measure** para uma métrica agregada (volume em MMm³), **Field** para um atributo calculado por linha, **Join** para relação que não está nas chaves "
         "e **Example query** para regra com vários passos (sobrecarga, disponibilidade). "
         "Um jargão não tem tipo fixo: vira sinônimo (*Resources*), Filter ou Measure, conforme o que significa.\n"
         "- **Meça de novo** a cada ajuste: o benchmark é o critério para dizer que o agente está pronto.\n"
         "- Referência: [Genie Agents na documentação](https://docs.databricks.com/aws/en/genie-agents/)."),
)

# --------------------------------------------------------------------------- célula de configuração (só no notebook)
CONFIG = ("# Configuração: rode esta célula (ou Run all). Os trechos abaixo saem prontos com o SEU catálogo, schema e sufixo.\n"
          "import re\n"
          "dbutils.widgets.text('catalogo', '', 'Catálogo (vazio = padrão)')\n"
          "dbutils.widgets.text('schema', 'genie_lab', 'Schema')\n"
          "SCH = dbutils.widgets.get('schema').strip() or 'genie_lab'\n"
          "CAT = dbutils.widgets.get('catalogo').strip() or spark.sql('SELECT current_catalog()').first()[0]\n"
          "SUF = re.sub(r'[^a-z0-9]+', '_', spark.sql('SELECT current_user()').first()[0].split('@')[0].lower()).strip('_')\n"
          "def trecho(texto):\n"
          "    print(texto.strip('\\n').replace('<catalogo>', CAT).replace('<schema>', SCH).replace('<sufixo>', SUF))\n"
          "print(f'Catálogo: {CAT} · schema: {SCH} · sufixo: {SUF}')\n")

TEM_PH = lambda txt: any(p in txt for p in ("<catalogo>", "<schema>", "<sufixo>"))

CAMPOS_UI = {"Question", "Evaluation note", "Ground truth SQL answer", "Synonyms", "SQL", "Usage Guidance", "Name", "Code",
             "Instructions", "General Instructions", "Nome", "Description", "Definition", "Business use"}

def py_str(txt):
    """Literal Python legível (aspas triplas, quebras de linha reais) para a célula de trecho."""
    if '"""' in txt or "\\" in txt or txt.endswith('"'):
        return json.dumps(txt, ensure_ascii=False)
    return '"""' + (("\n" + txt + "\n") if "\n" in txt else txt) + '"""'

COMECE = ("> ▶️ **Comece por aqui:** clique em **Run all** no topo do notebook (serverless serve). Cada caixa cinza com um texto para colar "
          "imprime logo abaixo a versão **pronta, com o seu catálogo, schema e sufixo**: copie o que aparece **embaixo** da caixa.\n>\n"
          "> Cada etapa começa com 🎯 **Objetivo** e ✅ **Pronto quando**, e os passos estão numerados (**Passo 1, Passo 2…**).")
ROTULO = lambda r: f"Campo: {r}" if r in CAMPOS_UI else ("Pergunta (cole no chat)" if r == "Pergunta" else r)

def titulo_md(txt):
    """'**Medida.** Em ...' -> '### Medida' + texto; mantém o resto como está."""
    m = re.match(r"^\*\*([^*]+?)\.?\*\*\s*(.*)$", txt, re.S)
    if m and not txt.startswith("**Antes"):
        return f"### {m.group(1)}" + (f"\n\n{m.group(2)}" if m.group(2) else "")
    return txt

# --------------------------------------------------------------------------- saída: notebook
def b64(nome):
    with open(os.path.join(IMG, nome), "rb") as fh:
        return base64.b64encode(fh.read()).decode()

def gera_ipynb(nome="lab-1-genie-agent", trechos=True):
    cells = []
    md = lambda src, att=None: cells.append({"cell_type": "markdown", "metadata": {}, "source": src, **({"attachments": att} if att else {})})
    toc = "\n".join(f"{i}. [{tt}](#{id_})" for i, (id_, tt, _) in enumerate(SECOES, 1))
    md(f"# {TITULO}\n\n{SUB}\n\n{COMECE}\n\n**Sumário**\n\n{toc}")
    code = lambda src: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": src})
    usa_config = trechos
    for id_, tt, blocos in SECOES:
        buf, att = [f'<a id="{id_}"></a>\n## {tt}\n'], {}
        for b in blocos:
            if b[0] == "md":
                buf.append(titulo_md(b[1]) + "\n")
            elif b[0] == "code" and usa_config:
                buf.append(f"#### {ROTULO(b[3])}\n")
                md("\n".join(buf), att); buf, att = [], {}
                code(f"# {ROTULO(b[3])} · copie o texto que aparece embaixo desta caixa\ntrecho({py_str(b[2])})")
            elif b[0] == "code":
                buf.append(f"#### {ROTULO(b[3])}\n```{b[1] if b[1] != 'text' else ''}\n{b[2]}\n```\n")
            elif b[0] == "img":
                # data URI: renderiza no Databricks (attachments não) e no GitHub
                buf.append(f"![{b[2]}](data:image/jpeg;base64,{b64(b[1])})\n\n*{b[2]}*\n")
        if buf:
            md("\n".join(buf), att)
        if id_ == "visao" and usa_config:
            md('<a id="config"></a>\n## Configuração\nRode a célula abaixo (qualquer compute; serverless serve). Se usou outro catálogo ou schema no setup, ajuste os campos no topo do notebook. '
               'Depois, rode cada célula de trecho (ou *Run all*): o texto sai pronto para copiar.')
            code(CONFIG)
    nb = {"nbformat": 4, "nbformat_minor": 5, "cells": cells,
          "metadata": {"language_info": {"name": "python"}, "kernelspec": {"name": "python3", "display_name": "Python 3"}}}
    for c in nb["cells"]:
        c["source"] = c["source"].splitlines(keepends=True)
    out = os.path.join(AQUI, f"{nome}.ipynb")
    json.dump(nb, open(out, "w"), ensure_ascii=False, indent=1)
    return out

# --------------------------------------------------------------------------- saída: HTML
def slug(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(t)).lower()
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return "s-" + re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def md2html(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    lines, out, i = s.split("\n"), [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i]); i += 1
            cel = lambda r: [c.strip() for c in r.strip("|").split("|")]
            th = "".join(f"<th>{c}</th>" for c in cel(rows[0]))
            tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cel(r)) + "</tr>" for r in rows[2:])
            out.append(f'<div class="tw"><table><tr>{th}</tr>{tb}</table></div>'); continue
        if re.match(r"^(\d+\.|-) ", l):
            tag = "ol" if l[0].isdigit() else "ul"; items = []
            while i < len(lines) and re.match(r"^(\d+\.|-) ", lines[i]):
                items.append(re.sub(r"^(\d+\.|-) ", "", lines[i])); i += 1
            start = f' start="{l.split(".")[0]}"' if tag == "ol" else ""
            out.append(f"<{tag}{start}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>"); continue
        if l.startswith("### "):
            out.append(f'<h3 id="{slug(l[4:])}">{l[4:]}</h3>')
        elif l.startswith("&gt; "):
            q = []
            while i < len(lines) and (lines[i].startswith("&gt; ") or lines[i] == "&gt;"):
                if lines[i] != "&gt;":
                    q.append(lines[i][5:])
                i += 1
            out.append(f'<div class="note">{"<br>".join(q)}</div>'); continue
        elif l.strip():
            out.append(f"<p>{l}</p>")
        i += 1
    return "\n".join(out)

CSS = """*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:#1b3139;background:#f7f8f9;line-height:1.6}
nav{position:fixed;top:0;left:0;bottom:0;width:260px;overflow:auto;background:#1b3139;color:#fff;padding:24px 18px}nav h2{font-size:15px;margin:0 0 14px;color:#ff8a73}
nav a{display:block;color:#dfe6ea;text-decoration:none;font-size:14px;padding:6px 8px;border-radius:6px}nav a:hover{background:#2c4752}
main{margin-left:260px;padding:32px 48px 80px;max-width:1240px}h1{margin:0 0 6px;font-size:30px}.sub{color:#5b6b75;margin:0 0 24px}
h2{margin-top:44px;padding-top:12px;border-top:3px solid #ff3621;font-size:22px}p,li{text-align:justify;max-width:900px}code{background:#eef1f3;padding:1px 5px;border-radius:4px;font-size:.92em}
.tw{overflow:auto}table{border-collapse:collapse;margin:12px 0;background:#fff}th,td{border:1px solid #dfe3e6;padding:7px 11px;text-align:left;font-size:14px}th{background:#eef1f3}
.note{background:#fff4f1;border-left:4px solid #ff3621;padding:10px 14px;margin:12px 0;max-width:900px}
.cb{position:relative;margin:8px 0 14px;max-width:1000px}nav a.ns{padding:2px 8px 2px 26px;font-size:12.5px;color:#c9d3d7;margin:0}.cb .lb{font-size:17px;font-weight:700;color:#1b3139;margin-top:14px}h3{font-size:22px;margin:34px 0 8px;padding-top:10px;border-top:1px dashed #d5dadd;color:#1b3139}
.cb pre{margin:4px 0 0;background:#0f1f26;color:#e8eef1;padding:12px 84px 12px 14px;border-radius:8px;overflow:auto;font-size:13px;white-space:pre-wrap}
.cb button{position:absolute;top:22px;right:8px;background:#ff3621;color:#fff;border:0;border-radius:5px;padding:4px 10px;font-size:12px;cursor:pointer}
figure{margin:14px 0 22px}figure img{max-width:100%;display:block;border:1px solid #dfe3e6;border-radius:8px;cursor:zoom-in;background:#fff}figcaption{font-size:13px;color:#5b6b75;margin-top:4px}
figure.full img{position:fixed;inset:2vh 2vw;width:96vw;height:96vh;object-fit:contain;z-index:9;cursor:zoom-out;background:rgba(15,31,38,.92);border:0}
@media(max-width:900px){nav{position:static;width:auto}main{margin:0;padding:20px}}"""
CFG_HTML = ('<div class="cfg"><b>Seus valores</b> (os trechos abaixo se atualizam): '
            '<label>E-mail <input id="cf-email" placeholder="maria.silva@empresa.com"></label>'
            '<label>Catálogo <input id="cf-cat" placeholder="main"></label>'
            '<label>Schema <input id="cf-sch" value="genie_lab"></label> <span id="cf-suf"></span></div>')
CSS += ".cfg{background:#fff;border:1px solid #ff3621;border-radius:8px;padding:12px 16px;margin:16px 0}.cfg label{display:inline-block;margin:4px 12px 4px 0}.cfg input{margin-left:6px;padding:4px 6px;border:1px solid #ccc;border-radius:4px;width:220px}#cf-suf{color:#5a6f77}"
JS = """(function(){const ids=['cf-email','cf-cat','cf-sch'];if(!document.getElementById('cf-email'))return;
const ls=window.localStorage;ids.forEach(i=>{const v=ls.getItem(i);if(v!==null)document.getElementById(i).value=v;});
function upd(){const e=document.getElementById('cf-email').value.trim(),c=document.getElementById('cf-cat').value.trim(),s=document.getElementById('cf-sch').value.trim();
const suf=e?e.split('@')[0].toLowerCase().replace(/[^a-z0-9]+/g,'_').replace(/^_+|_+$/g,''):'';
document.getElementById('cf-suf').textContent=suf?('sufixo: '+suf):'';
document.querySelectorAll('pre[data-t]').forEach(p=>{let t=p.dataset.t;if(c)t=t.split('<catalogo>').join(c);if(s)t=t.split('<schema>').join(s);if(suf)t=t.split('<sufixo>').join(suf);p.textContent=t;});
ids.forEach(i=>ls.setItem(i,document.getElementById(i).value));}
ids.forEach(i=>document.getElementById(i).addEventListener('input',upd));upd();})();
document.querySelectorAll('.cb button').forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(b.parentElement.querySelector('pre').innerText);b.textContent='Copiado';setTimeout(()=>b.textContent='Copiar',1500)});
document.querySelectorAll('figure').forEach(f=>f.onclick=()=>f.classList.toggle('full'));"""

def gera_html(nome="lab-1-genie-agent"):
    nav = ""
    for id_, tt, blocos in SECOES:
        nav += f'<a href="#{id_}">{html.escape(tt)}</a>'
        for b in blocos:
            if b[0] == "md" and titulo_md(b[1]).startswith("### ") and not titulo_md(b[1]).startswith("### Passo"):
                h = titulo_md(b[1]).split("\n")[0][4:]
                nav += f'<a class="ns" href="#{slug(html.escape(h, quote=False))}">{html.escape(h)}</a>'

    corpo = []
    for id_, tt, blocos in SECOES:
        corpo.append(f'<h2 id="{id_}">{html.escape(tt)}</h2>')
        for b in blocos:
            if b[0] == "md":
                corpo.append(md2html(titulo_md(b[1])))
            elif b[0] == "code":
                corpo.append(f'<div class="cb"><div class="lb">{html.escape(ROTULO(b[3]))}</div><button>Copiar</button><pre data-t="{html.escape(b[2], quote=True)}">{html.escape(b[2])}</pre></div>')
            elif b[0] == "img":
                corpo.append(f'<figure><img alt="{html.escape(b[2])}" src="data:image/jpeg;base64,{b64(b[1])}"><figcaption>{html.escape(b[2])}</figcaption></figure>')
    doc = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f"<title>{html.escape(TITULO)}</title><style>{CSS}</style></head><body><nav><h2>{html.escape(TITULO)}</h2>{nav}</nav>"
           f'<main><h1>{html.escape(TITULO)}</h1><p class="sub">{html.escape(SUB)}</p>{CFG_HTML if any(TEM_PH(b[2]) for _, _, bl in SECOES for b in bl if b[0] == "code") else ""}{"".join(corpo)}</main><script>{JS}</script></body></html>')
    out = os.path.join(AQUI, f"{nome}.html")
    open(out, "w").write(doc)
    return out

if __name__ == "__main__":
    for f in (gera_ipynb(), gera_html()):
        print(f, os.path.getsize(f) // 1024, "KB")
