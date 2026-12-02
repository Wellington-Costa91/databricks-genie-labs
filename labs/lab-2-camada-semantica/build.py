"""Gera o tutorial do Lab 2 (camada semântica no Unity Catalog) em .ipynb e .html, reaproveitando o gerador do Lab 1.

Uso: python3 build.py   (lê os prints de ./img e grava os dois arquivos nesta pasta)
Prints capturados em 2026-12-01 no workspace de teste; números dependem da data em que o setup rodou.
"""
import importlib.util, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lab1", os.path.join(AQUI, "..", "lab-1-genie-agent", "build.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

NOME = "lab-2-camada-semantica"
g.AQUI, g.IMG = AQUI, os.path.join(AQUI, "img")
g.TITULO = "Lab 2 · Camada semântica: do agente para a empresa"
g.SUB = "Workshop Genie · enriquece o que o Lab 1 construiu · dados fictícios de transporte de gás · ~25 minutos"
g.SECOES = []
meta = g.meta
secao = lambda id_, titulo, *b: g.SECOES.append((id_, titulo, list(b)))
T = lambda t: f"<catalogo>.<schema>.{t}_<sufixo>"
DOC = "https://docs.databricks.com/aws/en"

# YAML da metric view: fonte única no setup (setup/00-setup-dados.py, bloco YAML_MV), para o tutorial e o gabarito nunca divergirem.
_setup = open(os.path.join(AQUI, "..", "..", "setup", "00-setup-dados.py"), encoding="utf-8").read()
YAML = re.search(r'YAML_MV = """(.*?)"""', _setup, re.S).group(1).format(
    **{b: T(b) for b in ("medicao_diaria", "pontos_entrega", "distribuidoras")})

SQL_CONFERE = f"""SELECT malha,
       MEASURE(volume_medio_diario_mmm3) AS volume_mmm3_dia,
       MEASURE(utilizacao_capacidade)    AS utilizacao
FROM {T('mv_operacao_transporte')}
WHERE data_medicao > (SELECT MAX(data_medicao) FROM {T('medicao_diaria')}) - INTERVAL 30 DAYS
GROUP BY malha
ORDER BY malha"""

SQL_ARMADILHA = f"""-- Duas contas para "a utilização da Malha Nordeste": só uma está certa
SELECT ROUND(AVG(m.volume_mil_m3 / p.capacidade_contratada_mil_m3_dia), 3) AS media_das_razoes,
       ROUND(SUM(m.volume_mil_m3) / SUM(p.capacidade_contratada_mil_m3_dia), 3) AS razao_das_somas
FROM {T('medicao_diaria')} m
JOIN {T('pontos_entrega')} p USING (ponto_entrega_id)
WHERE p.malha = 'Malha Nordeste'"""

PAGES = [
    ("Sobrecarga de city gate", "sobrecarga, city gate sobrecarregado, ponto de entrega em sobrecarga, acima da capacidade",
     "City gate operando acima de 90% da capacidade contratada, na média dos últimos 7 dias com medição (dados fictícios).",
     "Um city gate (ponto de entrega) está em sobrecarga quando a utilização da capacidade passa de 90% na média dos últimos 7 dias com medição. "
     "Utilização da capacidade = volume entregue ÷ capacidade contratada no mesmo período (razão das somas). Considera só pontos ATIVO. "
     "Fonte oficial: medida Utilização da capacidade da metric view certificada mv_operacao_transporte.",
     "Pontos em sobrecarga entram na pauta da reunião semanal da operação.",
     [("Metric view", "MV_NOME"), ("Agente do Lab 1", "AGENTE")]),
    ("Disponibilidade operacional", "disponibilidade, meta de disponibilidade, SLA de disponibilidade, disponibilidade da malha",
     "Percentual do tempo em que os city gates ativos de uma malha ficaram sem ocorrência nos últimos 90 dias. Meta: 98,5% (dados fictícios).",
     "Disponibilidade operacional de uma malha = 1 − horas de ocorrência ÷ (pontos ativos × 24 h × 90 dias), nos últimos 90 dias, em %. "
     "A meta corporativa é 98,5%: abaixo disso, a malha está abaixo da meta.",
     "Malhas abaixo da meta entram na pauta da reunião de segunda.",
     [("Agente do Lab 1", "AGENTE")]),
    ("Polo Jandaia", "Jandaia, regional Jandaia, polo Jandaia",
     "Nome interno da Malha Nordeste de gasodutos (dados fictícios).",
     "Polo Jandaia é o nome usado internamente pela operação para a Malha Nordeste. Em dados e indicadores, filtrar por malha = 'Malha Nordeste'. "
     "Fonte oficial dos indicadores: metric view certificada mv_operacao_transporte (dimensão Malha).",
     "Termo usado nas reuniões e relatórios da operação.",
     [("Metric view", "MV_NOME")]),
]

WIKI_DESC = "Cadastro oficial dos city gates (pontos de entrega) da operação de transporte de gás: status, malha e capacidade contratada."
WIKI_CORPO = [
    ("O que é", "Cada linha é um ponto de entrega, também chamado de city gate ou estação de entrega: onde o gás sai do gasoduto e é entregue a uma distribuidora."),
    ("Como usar as colunas", "status_ponto: ATIVO, INATIVO ou EM_MANUTENCAO. Os indicadores da operação consideram só pontos ATIVO.\n"
                             "malha: Malha Norte, Nordeste ou Sudeste. A Malha Nordeste é chamada internamente de polo Jandaia.\n"
                             "capacidade_contratada_mil_m3_dia: capacidade contratada, em mil m³/dia. Base da utilização da capacidade.\n"
                             "observacao_interna: anotação de cadastro. Não usar em respostas nem relatórios."),
    ("Fonte oficial dos indicadores", "Volume transportado e utilização da capacidade: metric view mv_operacao_transporte (certificada). Dados fictícios do laboratório."),
]

AGENTE = "Operação de transporte de gás · <sufixo>"   # nome dado no Lab 1 (Etapa 1, passo 4)
MV_NOME = "mv_operacao_transporte_<sufixo>"
PERGUNTA = "Algum city gate do polo Jandaia está em sobrecarga?"

# --------------------------------------------------------------------------- conteúdo
secao("visao", "Visão geral",
  ("md", "No Lab 1 o agente aprendeu o negócio: a medida de volume, a regra de sobrecarga, a fórmula de disponibilidade e o jargão “polo Jandaia”. "
         "Esse conhecimento vale **só dentro daquele agente**. Neste lab ele sobe para o **Unity Catalog**, na camada semântica, e passa a valer "
         "para **toda a empresa**: outros agentes, dashboards e o Genie One."),
  ("md", "| O que o agente sabe (Lab 1) | Para onde vai (Lab 2) | Componente |\n|---|---|---|\n"
         "| Medida *volume transportado*, instrução de MMm³/dia, utilização | Medidas com fórmula única | **Metric view** |\n"
         "| Sinônimos *city gate*, *estado*; “só pontos ativos” | `synonyms`, `display_name` e `filter` da metric view | **Metric view** |\n"
         "| — | Selo de fonte oficial | **Certificação** |\n"
         "| Regra de sobrecarga (exemplo de query) | Conceito governado | **Page** |\n"
         "| Fórmula e meta de disponibilidade | Conceito governado | **Page** |\n"
         "| Jargão “polo Jandaia” (filtro) | Termo do glossário | **Page** |\n"
         "| Coluna `observacao_interna` oculta no agente | Documentação da tabela (o que é e por que não usar) | **Wiki** (Beta, opcional) |"),
  ("md", f"Juntos, esses componentes formam a [Unity Catalog semantics]({DOC}/uc-semantics/): o **conhecimento modelado** da "
         f"[Genie Ontology]({DOC}/genie/genie-ontology/), que o Genie One combina com o que aprende sozinho do uso."),
  ("md", "| Etapa | O que fazer | Resultado esperado |\n|---|---|---|\n"
         "| 0 | Perguntar no Genie One (antes) | Não reconhece “polo Jandaia” |\n"
         "| 1 | Criar a metric view | KPIs definidos uma vez |\n"
         "| 2 | Certificar a metric view | Selo de fonte oficial |\n"
         "| 3 | Criar 3 Pages | Conceitos de negócio governados |\n"
         "| 4 | Wiki da tabela (opcional) | Tabela documentada |\n"
         "| 5 | Ligar a metric view ao agente | O agente usa a métrica oficial |\n"
         "| 6 | Perguntar no Genie One (depois) | Resposta certa, citando a Genie Ontology |"),
  ("md", "> **Antes de começar:** o Lab 1 concluído (tabelas e o agente `Operação de transporte de gás · <sufixo>`) e o **domínio da turma** "
         "criado e publicado pelo instrutor em *Discover* (ex.: *Operação de transporte (workshop)*). Wikis estão em **Beta**: a Etapa 4 só vale "
         "se o admin tiver habilitado o recurso em *Previews*."),
)

secao("e0", "Etapa 0 · O teste do antes (Genie One)",
  meta("registrar como o Genie One responde hoje, antes da camada semântica.",
       "o Genie One **não reconhece** “polo Jandaia” (diz que não encontrou ou pede confirmação)."),
  ("md", "**Passo 1 · Perguntar.** Abra o **Genie One** (seletor de apps, canto superior direito), abra uma **conversa nova** e pergunte:"),
  ("code", "text", PERGUNTA, "Pergunta"),
  ("md", "**Passo 2 · Observar.** O Genie One acha o agente do Lab 1, mas **não confia** no jargão: “polo Jandaia” não existe em nenhuma tabela nem em nenhuma "
         "definição da empresa. O filtro que ensina isso está preso dentro do agente."),
  ("img", "06a-genie-one-antes.jpg", "Antes: “Não encontrei nenhum registro de polo Jandaia”."),
  ("md", "> Guarde esta conversa: na Etapa 6, a mesma pergunta é refeita depois da camada semântica."),
)

secao("e1", "Etapa 1 · Metric view: o KPI definido uma vez",
  meta("criar a metric view `mv_operacao_transporte_<sufixo>` com as medidas oficiais (leitura de ~2 min + ~6 min de prática).",
       "o modo **UI** da metric view mostra **3 medidas**, **6 campos** e **2 joins**, e ela está salva."),
  ("md", "### O problema: uma pergunta, várias respostas\n\n"
         "“Qual a utilização da capacidade da Malha Nordeste?” parece uma pergunta simples. Na prática, cada lugar que responde "
         "escreve a própria conta: o analista no SQL editor, o dashboard da operação, o agente do Lab 1, um segundo agente de outra área. "
         "No Lab 1, a regra certa ficou **dentro do agente** (exemplos e instruções): o dashboard e os outros agentes não a enxergam. "
         "Basta uma diferença de fórmula, de período ou de filtro (incluir pontos inativos, por exemplo) para a mesma reunião ter dois números."),
  ("md", "### Por que a conta erra fácil: razão não se soma nem se tira média\n\n"
         "Utilização é uma **razão** (volume ÷ capacidade). Uma razão é uma medida **não aditiva** (Kimball): não se pode somar nem tirar a "
         "média de percentuais já calculados. Exemplo com dois city gates em um dia:\n\n"
         "| City gate | Capacidade | Volume entregue | Utilização |\n|---|---:|---:|---:|\n"
         "| A (pequeno) | 100 | 95 | 95% |\n| B (grande) | 1.000 | 500 | 50% |\n"
         "| **Média das razões** | | | **72,5%** |\n| **Razão das somas** (595 ÷ 1.100) | | | **54,1%** |\n\n"
         "A média das razões dá o mesmo peso ao ponto pequeno e ao grande e diz que a malha está 72,5% ocupada. "
         "A capacidade real usada é **54,1%**. O erro cresce quando se agrupa por mês, por UF ou por malha: cada agrupamento exige refazer a conta "
         "a partir das somas, não a partir dos percentuais."),
  ("md", "**Com os dados do lab (opcional).** Rode no SQL editor as duas contas para a Malha Nordeste:"),
  ("code", "sql", SQL_ARMADILHA, "SQL (opcional)"),
  ("md", "No teste, a média das razões deu **75,8%** e a razão das somas **78,4%**. Os dois números parecem plausíveis, e nada no "
         "resultado indica qual está errado."),
  ("md", "### O que a metric view resolve\n\n"
         f"Uma **metric view** é um objeto do Unity Catalog que define cada medida **uma vez**, separada das dimensões usadas para agrupar e "
         f"filtrar ([documentação]({DOC}/uc-semantics/metric-views/)).\n\n"
         "| Problema | Como a metric view resolve |\n|---|---|\n"
         "| Cada ferramenta reescreve a fórmula | A mesma definição é lida pelo SQL editor, notebooks, dashboards, Genie Agents, alertas e "
         "ferramentas de BI externas (Power BI, Tableau, Sigma) |\n"
         "| Razão errada ao agrupar | A medida é declarada como razão das somas; ao agrupar por qualquer dimensão, o motor gera a conta correta |\n"
         "| Filtro esquecido (pontos inativos) | O `filter` faz parte da definição e vale em toda consulta |\n"
         "| Nomes técnicos que o agente não entende | `display_name` e `synonyms` (*city gate*, *estado*, *polo*) aumentam a precisão dos agentes; "
         "`format` padroniza casas decimais e percentual |\n"
         "| Mudança de regra | Ajusta-se em um lugar só e todos os consumidores passam a usar a regra nova |\n"
         "| Qual é a fonte oficial? | Certificação (Etapa 2) e permissões do Unity Catalog, como em qualquer tabela |"),
  ("md", "> **No Lab 1** a regra vivia no agente. **Aqui** ela passa a ser um ativo da empresa: o agente (Etapa 5) e o Genie One (Etapa 6) "
         "usam a mesma conta que um dashboard usaria."),
  ("md", "### Mão na massa\n\nSiga os passos 1 a 6 abaixo."),
  ("md", "**Passo 1 · Criar.** Em **Catalog**, abra o seu schema e clique em **Create › Metric view**:"),
  ("img", "01a-criar-metric-view.jpg", "Create › Metric view no schema do lab."),
  ("md", "**Passo 2 · Nome.** No campo **Name**, cole:"),
  ("code", "text", "mv_operacao_transporte_<sufixo>", "Name"),
  ("img", "01b-nome.jpg", "Nome e local da metric view."),
  ("md", "**Passo 3 · Fonte.** Clique em **Select source** e escolha a tabela de medição:"),
  ("code", "text", "medicao_diaria_<sufixo>", "Source"),
  ("img", "01c-origem.jpg", "A tabela de medição como fonte (fato)."),
  ("md", "**Passo 4 · Modo YAML.** O editor abre no modo **UI**, com uma medida `Count` e as colunas da fonte. Clique no botão `< >` para mudar para o modo **YAML**:"),
  ("img", "01d-yaml-padrao.jpg", "YAML inicial gerado pela UI."),
  ("md", "**Passo 5 · Colar a definição.** Selecione tudo no editor (**Ctrl/Cmd + A**), apague e cole a definição abaixo. Ela traz o que o agente do Lab 1 sabia: as medidas, os sinônimos, o filtro de pontos ativos e o "
         "significado de “polo Jandaia” no comentário da malha:"),
  ("code", "yaml", YAML, "YAML"),
  ("img", "01e-yaml-colado.jpg", "A definição colada no editor YAML."),
  ("md", "**Passo 6 · Conferir e salvar.** Volte ao modo **UI**: aparecem **3 medidas**, **6 campos** e **2 joins**, com os nomes de negócio. Clique em **Save**."),
  ("img", "01f-metric-view-ui.jpg", "Measures (3), Fields (6), 2 joins e a prévia dos dados."),
  ("md", "> **Atalho:** no painel do **Genie Code** do editor, *Add a fact table* monta uma primeira versão a partir das tabelas. Revise sempre antes de salvar."),
  ("md", "**Opcional · Consultar no SQL editor.** Toda medida é lida com `MEASURE()`:"),
  ("code", "sql", SQL_CONFERE, "SQL"),
)

secao("e2", "Etapa 2 · Certificar a fonte oficial",
  meta("marcar a metric view como fonte oficial.", "aparece o **selo azul** ao lado do nome da metric view."),
  ("md", f"A certificação diz ao Genie e às pessoas qual ativo a empresa endossa ([documentação]({DOC}/data-governance/unity-catalog/certify-deprecate-data))."),
  ("md", "**Passo 1 · Certificar.** Na página da metric view, clique em **⋮** (canto superior direito) › **Assign certification**, marque **Certified** e clique em **Save**."),
  ("img", "02a-certificar.jpg", "Assign certification › Certified."),
  ("img", "02b-certificada.jpg", "Selo azul ao lado do nome e a tag Certified."),
  ("md", "> O oposto também existe: **Deprecated** marca o que não deve mais ser usado (ex.: uma tabela antiga de KPI)."),
)

def _page(i, nome, sin, desc, defin, uso, ativos):
    sinonimos = [x.strip() for x in sin.split(",")]
    return [("md", f"### Page {i} de 3 · {nome}"),
            ("md", "**Passo 1 · Criar.** No domínio da turma, clique em **Create › Create page**."),
            ("md", "**Passo 2 · Nome.** Clique em *Click to set page name* e cole:"),
            ("code", "text", nome + " · <sufixo>", "Nome"),
            ("md", f"**Passo 3 · Synonyms.** Clique no **+** ao lado de *Synonyms* e adicione **um sinônimo por vez** ({len(sinonimos)} no total). "
                   "Cole o primeiro, confirme com **Enter** e clique no **+** de novo para o próximo:"),
            *[("code", "text", x, f"Sinônimo {k} de {len(sinonimos)}") for k, x in enumerate(sinonimos, 1)],
            ("md", "**Passo 4 · Description.** Clique em *Add a short description* e cole:"),
            ("code", "text", desc, "Description"),
            ("md", "**Passo 5 · Definition.** Clique na linha logo abaixo do título **Definition** e cole:"),
            ("code", "text", defin, "Definition"),
            ("md", "**Passo 6 · Business use.** Clique na linha logo abaixo do título **Business use** e cole:"),
            ("code", "text", uso, "Business use"),
            ("md", f"**Passo 7 · Related Assets.** Clique em **Add related asset**, busque pelo nome e selecione "
                   f"({'um ativo' if len(ativos) == 1 else 'um de cada vez'}):"),
            *[("code", "text", {"MV_NOME": MV_NOME, "AGENTE": AGENTE}[v], k) for k, v in ativos],
            ("md", "**Passo 8 · Publicar.** Clique em **Publish**.")]

secao("e3", "Etapa 3 · Pages: os conceitos do negócio",
  meta("criar e publicar 3 Pages (Sobrecarga, Disponibilidade e Polo Jandaia) no domínio da turma, com o seu sufixo no nome.",
       "as 3 Pages aparecem como **Published** no domínio."),
  ("md", "Uma **Page** define um conceito de negócio em texto governado, dentro de um domínio. O Genie One usa a Page publicada como fonte oficial "
         f"e a cita na resposta ([documentação]({DOC}/uc-semantics/pages)). Rascunho vale só para quem criou; **publicada** vale para todos."),
  ("md", "São **3 Pages**, todas no mesmo formulário e com os mesmos **Passos 1 a 8**. Em **Discover**, abra o domínio da turma "
         "(ex.: *Operação de transporte (workshop)*). O formulário de uma Page nova é assim:"),
  ("img", "04a-page-form.jpg", "Formulário de uma Page: nome, domínio, dono, Synonyms (+), Description, Definition, Business use e Related Assets."),
  ("md", "> Use o seu sufixo no nome: as Pages são da **conta** e a turma inteira cria as mesmas três."),
  *_page(1, *PAGES[0]),
  ("img", "04b-page-ativos.jpg", "Related Assets: a metric view e o agente do Lab 1."),
  ("img", "04c-page-publicada.jpg", "Page publicada."),
  *_page(2, *PAGES[1]),
  ("img", "04d-page-disponibilidade.jpg", "Page Disponibilidade operacional, com a meta de 98,5%."),
  *_page(3, *PAGES[2]),
  ("img", "04e-page-jandaia.jpg", "O jargão vira termo do glossário da empresa."),
  ("md", "> **Domínio dos ativos (curador):** na página do domínio, **Add to Domain** inclui a metric view, as tabelas e o agente, para "
         "que apareçam juntos no Discover. Exige permissão de aplicar a tag do domínio."),
)

secao("e4", "Etapa 4 · Wiki da tabela (opcional, caso habilitado)",
  meta("documentar a tabela de pontos de entrega numa Wiki (só se o recurso estiver habilitado).",
       "a Wiki aparece publicada no topo da aba **Overview** da tabela. Sem o botão *Create wiki*, pule para a Etapa 5."),
  ("md", "**Para que serve.** A Page da Etapa 3 define um conceito que vale para vários ativos. A **Wiki** documenta **uma tabela**: o que cada "
         "linha representa, como usar as colunas, o que não usar e qual é a fonte oficial dos números. Fica no topo da aba *Overview* da tabela, "
         f"para quem abrir a tabela no Catalog ([documentação]({DOC}/uc-semantics/wikis))."),
  ("md", "> Wikis estão em **Beta**. Se o botão **Create wiki** não aparecer, o recurso não está habilitado: pule para a Etapa 5. "
         "Criar Wiki exige ser **dono** da tabela (quem rodou o setup é) ou ter `MANAGE`."),
  ("md", "**Passo 1 · Abrir a tabela.** Em **Catalog**, busque e abra a sua tabela de pontos de entrega:"),
  ("code", "text", T("pontos_entrega"), "Tabela"),
  ("md", "**Passo 2 · Criar.** Na aba **Overview**, clique em **Create wiki**. Se o aviso tiver sido fechado, use **⋮** (canto superior direito) › **Create wiki**. "
         "O editor abre com o comentário da tabela no corpo: **apague esse texto** antes de colar o conteúdo abaixo."),
  ("md", "**Passo 3 · Description.** No campo *Description* (o resumo de uma linha da tabela), cole:"),
  ("code", "text", WIKI_DESC, "Description"),
  ("md", "**Passo 4 · Corpo da Wiki.** São 3 seções. Para cada uma: digite o título, deixe-o como título no seletor **Text › Heading** da barra do editor "
         "(opcional) e cole o texto logo abaixo."),
  *[b for k, (tit, txt) in enumerate(WIKI_CORPO, 1)
      for b in (("code", "text", tit, f"Seção {k} de 3 · título"), ("code", "text", txt, f"Seção {k} de 3 · texto"))],
  ("md", "**Passo 5 · Publicar.** Clique em **Publish**. A Wiki aparece no topo da aba *Overview* (o resultado esperado é o print abaixo). "
         "*Save as draft* deixa a Wiki visível só para quem pode ver rascunhos."),
  ("img", "03a-wiki.jpg", "Wiki publicada: descrição no topo e as 3 seções (O que é, Como usar as colunas, Fonte oficial dos indicadores)."),
  ("md", "> **Atalho:** o painel do **Genie Code** no editor da Wiki pode redigir uma primeira versão a partir das colunas. Revise antes de publicar."),
)

secao("e5", "Etapa 5 · O agente usa a métrica oficial",
  meta("ligar a metric view ao agente do Lab 1 e ver o agente usar a medida oficial.",
       "**Knowledge** mostra 5 itens e o SQL gerado usa `MEASURE(utilizacao_capacidade)`."),
  ("md", "**Passo 1 · Abrir o agente.** Em **Genie Agents**, abra o seu agente do Lab 1:"),
  ("code", "text", AGENTE, "Agente do Lab 1"),
  ("md", "**Passo 2 · Adicionar a metric view.** Clique em **Configure › Resources**. Em **Knowledge**, clique em **Add › Metric View**:"),
  ("img", "05a-agente-add.jpg", "Add › Metric View."),
  ("md", "**Passo 3 · Selecionar.** Busque e selecione a metric view e clique em **Confirm**:"),
  ("code", "text", MV_NOME, "Metric view"),
  ("img", "05b-selecionar-mv.jpg", "Seleção da metric view."),
  ("img", "05c-mv-no-agente.jpg", "Knowledge com 5 itens: as 4 tabelas e a metric view."),
  ("md", "**Passo 4 · Perguntar.** Na aba **Chat** do agente, pergunte:"),
  ("code", "text", "Qual a utilização da capacidade de cada malha nos últimos 30 dias?", "Pergunta"),
  ("md", "O agente avisa que usa **a metric view oficial** e chama a Malha Nordeste de **polo Jandaia**, com o mesmo número do SQL da Etapa 1:"),
  ("img", "05d-resposta-agente.jpg", "Resposta usando a metric view."),
  ("md", "**Passo 5 · Ver o SQL.** Na resposta, clique em **Show code**: a consulta usa `MEASURE(utilizacao_capacidade)`: a fórmula não é mais reescrita pelo agente."),
  ("img", "05e-codigo-measure.jpg", "SQL gerado com MEASURE()."),
)

secao("e6", "Etapa 6 · Validar no Genie One (depois)",
  meta("refazer a pergunta da Etapa 0 e ver a camada semântica em ação.",
       "a resposta aponta o city gate em sobrecarga e mostra o selo **Genie Ontology**, com as Pages citadas."),
  ("md", "**Passo 1 · Perguntar de novo.** Volte ao **Genie One**, abra uma **conversa nova** e repita a pergunta da Etapa 0:"),
  ("code", "text", PERGUNTA, "Pergunta"),
  ("md", "Agora a resposta junta tudo: a Page **Polo Jandaia** traduz o jargão, a Page **Sobrecarga** traz a regra (90%, 7 dias) e o agente calcula "
         "pela métrica oficial. No teste: **City gate Fortaleza, 94,7%** (o número muda com a data do setup)."),
  ("img", "06b-genie-one-depois.jpg", "Depois: resposta certa e a nota com as duas definições."),
  ("md", "**Passo 2 · Ver a fonte.** Abaixo da resposta, clique em **Genie Ontology (2)** para ver as Pages citadas:"),
  ("img", "06c-genie-ontology.jpg", "As duas Pages usadas como conhecimento modelado."),
  ("md", "> **Se não citar a Page:** confira se ela está **publicada**, espere alguns minutos (nos testes, a Page levou alguns minutos para entrar) "
         "e use uma conversa nova (o Genie One lê conversas anteriores)."),
)

secao("fim", "O que levar deste lab",
  ("md", "- **O agente ensina uma área; a camada semântica ensina a empresa.** O que foi ajustado no Lab 1 agora vale para qualquer agente, dashboard e para o Genie One.\n"
         "- **Metric view** para o número (uma fórmula, com sinônimos e formato); **Page** para o conceito e o jargão; **Wiki** para o uso de uma tabela; **certificação** para dizer qual é a fonte oficial.\n"
         "- **Razão se calcula como razão das somas**, e a metric view garante isso para todos.\n"
         "- **Validar é perguntar:** a mesma pergunta antes e depois mostra o efeito, com a fonte citada.\n"
         f"- Referência: [Unity Catalog semantics]({DOC}/uc-semantics/) · [Metric views]({DOC}/uc-semantics/metric-views/) · "
         f"[Pages]({DOC}/uc-semantics/pages) · [Genie Ontology]({DOC}/genie/genie-ontology/)."),
)

if __name__ == "__main__":
    for f in (g.gera_ipynb(NOME), g.gera_html(NOME)):
        print(f, os.path.getsize(f) // 1024, "KB")
