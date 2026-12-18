# Databricks notebook source
# MAGIC %md
# MAGIC # Laboratório Genie — setup dos dados
# MAGIC
# MAGIC Cria, em um único passo, os **dados fictícios de transporte de gás** usados nos labs: 4 tabelas com comentários, chaves primárias e estrangeiras.
# MAGIC
# MAGIC **Cada participante tem as próprias tabelas.** O nome de cada tabela recebe automaticamente um sufixo com o seu usuário
# MAGIC (a parte antes do `@`, com `.`, `-` e outros caracteres trocados por `_`). Exemplo: `maria.silva@empresa.com.br` → `pontos_entrega_maria_silva`.
# MAGIC Assim várias pessoas usam o mesmo schema sem conflito, e fica fácil identificar de quem é cada tabela.
# MAGIC
# MAGIC **Como usar:** preencha catálogo e schema no topo (ou mantenha os padrões) e clique em **Run all**. Ao final aparecem os nomes das suas tabelas.
# MAGIC Funciona em **serverless** e em **cluster provisionado** com Unity Catalog (modo de acesso *Standard* ou *Dedicated*, DBR 15.4 LTS ou superior). A checagem da metric view do Lab 2 pede serverless ou DBR 17.3+; em runtime menor ela aparece como ❌ sem interromper o setup.
# MAGIC Pode ser executado de novo sem efeitos colaterais: as suas tabelas são recriadas.
# MAGIC
# MAGIC Opcional (instrutor): o campo **3** cria um Genie Agent já curado com as suas tabelas (gabarito ou plano B).
# MAGIC O Lab 2 (camada semântica) é feito na UI pelo próprio participante: 3 Pages em rascunho (Draft) no domínio da turma. As Pages são removidas no Discover.
# MAGIC
# MAGIC **Checagem do Lab 2 (sempre roda, não interrompe o setup):** testa no ambiente o domínio e a criação de Page (e, como extra, metric view, certificação e Wiki) e mostra uma tabela ✅/⚠️/❌ com a correção de cada item.
# MAGIC Informe no campo **7** o domínio que a turma vai usar para testar também a criação de Page (um rascunho de teste é criado e apagado na hora).
# MAGIC O campo **6** (instrutor) cria a metric view do Lab 2 já pronta e certificada (gabarito ou plano B); com o campo **3**, ela entra também no agente gabarito.
# MAGIC
# MAGIC **Pré-requisitos:** `USE CATALOG` + `CREATE SCHEMA` no catálogo (ou um schema existente com `CREATE TABLE`), `CAN USE` em um SQL warehouse pro ou serverless e o entitlement *Databricks SQL access*.
# MAGIC
# MAGIC > Todos os dados são **fictícios** e gerados de forma determinística; não representam a operação real.

# COMMAND ----------

import json, re

dbutils.widgets.text("catalogo", "ntag_hackthon_2026", "1. Catálogo (vazio = catálogo padrão)")
dbutils.widgets.text("schema", "genie_lab", "2. Schema")
dbutils.widgets.dropdown("criar_agente", "nao", ["nao", "sim"], "3. Criar agente gabarito (instrutor)")
dbutils.widgets.text("warehouse_id", "7be2fe903af77b8c", "4. SQL warehouse do gabarito (vazio = automático)")
dbutils.widgets.dropdown("apagar_tudo", "nao", ["nao", "sim"], "5. Apagar as minhas tabelas")
dbutils.widgets.dropdown("criar_mv", "nao", ["nao", "sim"], "6. Lab 2: criar metric view gabarito (instrutor)")
dbutils.widgets.text("dominio", "workshop-databricks", "7. Lab 2: domínio da turma (tag ou nome)")

APAGAR = dbutils.widgets.get("apagar_tudo") == "sim"
CRIAR_AGENTE = dbutils.widgets.get("criar_agente") == "sim" and not APAGAR
CATALOGO = dbutils.widgets.get("catalogo").strip() or spark.sql("SELECT current_catalog()").first()[0]
SCHEMA = dbutils.widgets.get("schema").strip() or "genie_lab"
FQ = f"`{CATALOGO}`.`{SCHEMA}`"

USUARIO = spark.sql("SELECT current_user()").first()[0]
SUFIXO = re.sub(r"[^a-z0-9]+", "_", USUARIO.split("@")[0].lower()).strip("_")
BASE = ["distribuidoras", "pontos_entrega", "medicao_diaria", "ocorrencias_operacionais"]
N = {b: f"{b}_{SUFIXO}" for b in BASE}           # nome de cada tabela com o sufixo do usuário
T = lambda b: f"{CATALOGO}.{SCHEMA}.{N[b]}"       # nome de 3 níveis usado pelo Genie
TITULO_AGENTE = f"Operação de transporte (gabarito) · {SUFIXO}"
print(f"Usuário: {USUARIO} · sufixo: _{SUFIXO}")
print(f"Destino: {CATALOGO}.{SCHEMA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Opcional: apagar as minhas tabelas
# MAGIC Só roda se o campo **5** = `sim`. Remove apenas as **suas** tabelas (com o seu sufixo) e o seu agente gabarito, se existir. Também apaga a sua metric view do Lab 2. O schema e as tabelas dos colegas ficam intactos.

# COMMAND ----------

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()


def listar_agentes():
    """Todos os Genie Agents visíveis para o usuário (paginado)."""
    out, token = [], None
    for _ in range(50):
        q = {"page_size": 100}
        if token:
            q["page_token"] = token
        r = w.api_client.do("GET", "/api/2.0/genie/spaces", query=q)
        out += r.get("spaces", [])
        token = r.get("next_page_token")
        if not token:
            break
    return out


if APAGAR:
    for s in listar_agentes():
        if s.get("title") == TITULO_AGENTE:
            w.api_client.do("DELETE", f"/api/2.0/genie/spaces/{s['space_id']}")
            print("Agente removido:", s["space_id"])
    spark.sql(f"DROP VIEW IF EXISTS {FQ}.`mv_operacao_transporte_{SUFIXO}`")   # metric view do Lab 2
    spark.sql(f"DROP VIEW IF EXISTS {FQ}.`zz_checagem_mv_{SUFIXO}`")           # sobra da checagem, se houver
    for b in reversed(BASE):
        spark.sql(f"DROP TABLE IF EXISTS {FQ}.`{N[b]}`")
    print(f"Tabelas _{SUFIXO} removidas de {CATALOGO}.{SCHEMA}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Schema e tabelas

# COMMAND ----------

if not APAGAR:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {FQ} COMMENT 'Laboratório Genie: dados fictícios de transporte de gás natural'")
    # Ordem inversa por causa das chaves estrangeiras
    for b in reversed(BASE):
        spark.sql(f"DROP TABLE IF EXISTS {FQ}.`{N[b]}`")

    spark.sql(f"""
CREATE TABLE {FQ}.`{N['distribuidoras']}` (
  distribuidora_id INT NOT NULL COMMENT 'Identificador da distribuidora',
  nome_distribuidora STRING COMMENT 'Nome da distribuidora local de gás canalizado (fictício)',
  uf STRING COMMENT 'Sigla do estado da distribuidora',
  regiao STRING COMMENT 'Região do país: Norte, Nordeste ou Sudeste',
  CONSTRAINT distribuidoras_pk_{SUFIXO} PRIMARY KEY (distribuidora_id)
) COMMENT 'Distribuidoras (clientes) que recebem o gás nos pontos de entrega. Dados fictícios.'
""")
    spark.sql(f"""
INSERT INTO {FQ}.`{N['distribuidoras']}` VALUES
 (1,'Distribuidora Amazonas','AM','Norte'), (2,'Distribuidora Ceará','CE','Nordeste'),
 (3,'Distribuidora Rio Grande do Norte','RN','Nordeste'), (4,'Distribuidora Paraíba','PB','Nordeste'),
 (5,'Distribuidora Pernambuco','PE','Nordeste'), (6,'Distribuidora Alagoas','AL','Nordeste'),
 (7,'Distribuidora Sergipe','SE','Nordeste'), (8,'Distribuidora Bahia','BA','Nordeste'),
 (9,'Distribuidora Espírito Santo','ES','Sudeste'), (10,'Distribuidora Rio de Janeiro','RJ','Sudeste')
""")

    spark.sql(f"""
CREATE TABLE {FQ}.`{N['pontos_entrega']}` (
  ponto_entrega_id STRING NOT NULL COMMENT 'Código do ponto de entrega (city gate)',
  nome_ponto STRING COMMENT 'Nome do ponto de entrega, também chamado de city gate ou estação de entrega',
  municipio STRING COMMENT 'Município onde fica o ponto de entrega',
  uf STRING COMMENT 'Sigla do estado do ponto de entrega',
  malha STRING COMMENT 'Malha de gasodutos que atende o ponto: Malha Norte, Malha Nordeste ou Malha Sudeste',
  distribuidora_id INT COMMENT 'Distribuidora que recebe o gás neste ponto',
  status_ponto STRING COMMENT 'Situação do ponto: ATIVO, INATIVO ou EM_MANUTENCAO',
  capacidade_contratada_mil_m3_dia DOUBLE COMMENT 'Capacidade contratada do ponto, em mil m³ por dia',
  observacao_interna STRING COMMENT 'Anotação interna de cadastro; não usar em respostas',
  CONSTRAINT pontos_entrega_pk_{SUFIXO} PRIMARY KEY (ponto_entrega_id),
  CONSTRAINT pontos_entrega_distribuidora_fk_{SUFIXO} FOREIGN KEY (distribuidora_id) REFERENCES {FQ}.`{N['distribuidoras']}` (distribuidora_id)
) COMMENT 'Cadastro dos pontos de entrega (city gates) onde o gás é entregue às distribuidoras. Dados fictícios.'
""")
    spark.sql(f"""
INSERT INTO {FQ}.`{N['pontos_entrega']}` VALUES
 ('PE-AM-01','City gate Manaus','Manaus','AM','Malha Norte',1,'ATIVO',4200,'cadastro revisado'),
 ('PE-AM-02','City gate Coari','Coari','AM','Malha Norte',1,'ATIVO',650,NULL),
 ('PE-AM-03','City gate Iranduba','Iranduba','AM','Malha Norte',1,'INATIVO',300,'desativado'),
 ('PE-CE-01','City gate Fortaleza','Fortaleza','CE','Malha Nordeste',2,'ATIVO',1900,NULL),
 ('PE-CE-02','City gate Pecém','São Gonçalo do Amarante','CE','Malha Nordeste',2,'ATIVO',2600,'térmica'),
 ('PE-RN-01','City gate Natal','Natal','RN','Malha Nordeste',3,'ATIVO',900,NULL),
 ('PE-RN-02','City gate Mossoró','Mossoró','RN','Malha Nordeste',3,'EM_MANUTENCAO',350,NULL),
 ('PE-PB-01','City gate João Pessoa','João Pessoa','PB','Malha Nordeste',4,'ATIVO',800,NULL),
 ('PE-PB-02','City gate Campina Grande','Campina Grande','PB','Malha Nordeste',4,'ATIVO',420,NULL),
 ('PE-PE-01','City gate Recife','Recife','PE','Malha Nordeste',5,'ATIVO',2100,NULL),
 ('PE-PE-02','City gate Ipojuca','Ipojuca','PE','Malha Nordeste',5,'ATIVO',3100,'complexo portuário'),
 ('PE-PE-03','City gate Vitória de Santo Antão','Vitória de Santo Antão','PE','Malha Nordeste',5,'ATIVO',380,NULL),
 ('PE-AL-01','City gate Maceió','Maceió','AL','Malha Nordeste',6,'ATIVO',950,NULL),
 ('PE-AL-02','City gate Marechal Deodoro','Marechal Deodoro','AL','Malha Nordeste',6,'INATIVO',200,'desativado'),
 ('PE-SE-01','City gate Aracaju','Aracaju','SE','Malha Nordeste',7,'ATIVO',700,NULL),
 ('PE-SE-02','City gate Laranjeiras','Laranjeiras','SE','Malha Nordeste',7,'ATIVO',1200,NULL),
 ('PE-BA-01','City gate Salvador','Salvador','BA','Malha Nordeste',8,'ATIVO',2300,NULL),
 ('PE-BA-02','City gate Camaçari','Camaçari','BA','Malha Nordeste',8,'ATIVO',3800,'polo industrial'),
 ('PE-BA-03','City gate Feira de Santana','Feira de Santana','BA','Malha Nordeste',8,'ATIVO',600,NULL),
 ('PE-BA-04','City gate Catu','Catu','BA','Malha Nordeste',8,'EM_MANUTENCAO',450,NULL),
 ('PE-ES-01','City gate Vitória','Vitória','ES','Malha Sudeste',9,'ATIVO',1700,NULL),
 ('PE-ES-02','City gate Linhares','Linhares','ES','Malha Sudeste',9,'ATIVO',900,NULL),
 ('PE-ES-03','City gate Aracruz','Aracruz','ES','Malha Sudeste',9,'ATIVO',1100,NULL),
 ('PE-RJ-01','City gate Macaé','Macaé','RJ','Malha Sudeste',10,'ATIVO',2400,NULL),
 ('PE-RJ-02','City gate Campos dos Goytacazes','Campos dos Goytacazes','RJ','Malha Sudeste',10,'ATIVO',1300,NULL)
""")

    spark.sql(f"""
CREATE TABLE {FQ}.`{N['medicao_diaria']}` (
  data_medicao DATE NOT NULL COMMENT 'Dia operacional da medição',
  ponto_entrega_id STRING NOT NULL COMMENT 'Ponto de entrega medido',
  volume_mil_m3 DOUBLE COMMENT 'Volume entregue no dia, em mil m³ (dividir por 1000 para MMm³)',
  pressao_kgf_cm2 DOUBLE COMMENT 'Pressão média de entrega no dia, em kgf/cm²',
  origem_medicao STRING COMMENT 'Origem do dado: TELEMETRIA ou MANUAL',
  CONSTRAINT medicao_diaria_pk_{SUFIXO} PRIMARY KEY (data_medicao, ponto_entrega_id),
  CONSTRAINT medicao_diaria_ponto_fk_{SUFIXO} FOREIGN KEY (ponto_entrega_id) REFERENCES {FQ}.`{N['pontos_entrega']}` (ponto_entrega_id)
) COMMENT 'Medição diária do volume entregue em cada ponto de entrega. Últimos 180 dias. Dados fictícios.'
""")
    # Determinístico: o "aleatório" vem do hash (ponto, dia). Pontos inativos param de medir há 120 dias.
    spark.sql(f"""
INSERT INTO {FQ}.`{N['medicao_diaria']}`
SELECT d.data_medicao, p.ponto_entrega_id,
       ROUND(p.capacidade_contratada_mil_m3_dia
             * (0.55 + (ABS(xxhash64(p.ponto_entrega_id)) % 45) / 100.0
                + 0.16 * ((ABS(xxhash64(p.ponto_entrega_id, d.data_medicao)) % 1000) / 1000.0 - 0.5))
             * CASE WHEN dayofweek(d.data_medicao) IN (1, 7) THEN 0.85 ELSE 1.0 END
             * CASE WHEN p.status_ponto = 'EM_MANUTENCAO' AND d.data_medicao >= date_sub(current_date(), 10) THEN 0.2 ELSE 1.0 END, 1),
       ROUND(35 + (ABS(xxhash64(d.data_medicao, p.ponto_entrega_id)) % 150) / 10.0, 1),
       CASE WHEN ABS(xxhash64(p.ponto_entrega_id, d.data_medicao, 'o')) % 20 = 0 THEN 'MANUAL' ELSE 'TELEMETRIA' END
FROM {FQ}.`{N['pontos_entrega']}` p
CROSS JOIN (SELECT explode(sequence(date_sub(current_date(), 180), date_sub(current_date(), 1))) AS data_medicao) d
WHERE p.status_ponto <> 'INATIVO' OR d.data_medicao < date_sub(current_date(), 120)
""")

    spark.sql(f"""
CREATE TABLE {FQ}.`{N['ocorrencias_operacionais']}` (
  ocorrencia_id INT NOT NULL COMMENT 'Identificador da ocorrência',
  ponto_entrega_id STRING COMMENT 'Ponto de entrega afetado',
  data_inicio DATE COMMENT 'Dia de início da ocorrência',
  tipo_ocorrencia STRING COMMENT 'Tipo: MANUTENCAO_PROGRAMADA, FALHA_MEDICAO, RESTRICAO_PRESSAO ou PARADA_CLIENTE',
  duracao_horas DOUBLE COMMENT 'Duração da ocorrência em horas',
  CONSTRAINT ocorrencias_pk_{SUFIXO} PRIMARY KEY (ocorrencia_id),
  CONSTRAINT ocorrencias_ponto_fk_{SUFIXO} FOREIGN KEY (ponto_entrega_id) REFERENCES {FQ}.`{N['pontos_entrega']}` (ponto_entrega_id)
) COMMENT 'Ocorrências operacionais registradas nos pontos de entrega nos últimos 180 dias. Dados fictícios.'
""")
    spark.sql(f"""
INSERT INTO {FQ}.`{N['ocorrencias_operacionais']}`
SELECT r.id + 1,
       p.ponto_entrega_id,
       date_sub(current_date(), CAST(1 + (r.id * 37) % 175 AS INT)),
       element_at(array('MANUTENCAO_PROGRAMADA','FALHA_MEDICAO','RESTRICAO_PRESSAO','PARADA_CLIENTE'), CAST(1 + (r.id * 7) % 4 AS INT)),
       CAST(2 + (r.id * 13) % 46 AS DOUBLE)
FROM (SELECT id FROM range(60)) r
JOIN (SELECT ponto_entrega_id, row_number() OVER (ORDER BY ponto_entrega_id) - 1 AS n
      FROM {FQ}.`{N['pontos_entrega']}` WHERE status_ponto <> 'INATIVO') p
  ON p.n = (r.id * 11) % 23
""")

    contagem = {b: spark.table(T(b)).count() for b in BASE}
    linhas = "".join(f"<tr><td><code>{T(b)}</code></td><td style='text-align:right'>{contagem[b]:,}</td></tr>" for b in BASE)
    displayHTML(f"""<div style="font-family:sans-serif">
<h3 style="color:#1b3139">Pronto! Suas tabelas (sufixo <code>_{SUFIXO}</code>)</h3>
<table style="border-collapse:collapse"><tr><th style="text-align:left">Tabela</th><th>Linhas</th></tr>{linhas}</table>
<p><b>Próximo passo (Lab 1):</b> <i>New › Genie Agent › Select tables manually</i> e selecione as 4 tabelas acima no schema <code>{CATALOGO}.{SCHEMA}</code>.</p></div>""")
else:
    print('Campo 5 = sim: limpeza feita; tabelas não recriadas.')

# COMMAND ----------

# MAGIC %md
# MAGIC ## Antes do Lab 2: criar o domínio da turma (admin ou curador, uma vez)
# MAGIC Quem cria precisa de *MANAGE DISCOVER* (admins de conta e de workspace já têm). A turma inteira cria as Pages neste domínio.
# MAGIC ([documentação](https://docs.databricks.com/aws/en/uc-semantics/domains))
# MAGIC
# MAGIC 1. Abra **Discover** e clique em **Create domain** (canto superior direito).
# MAGIC 2. **Source:** deixe **New tag** e digite o nome da tag (é este nome que vai no campo **7** deste setup; domínio principal não aceita `/`):
# MAGIC ```
# MAGIC workshop_genie
# MAGIC ```
# MAGIC 3. **Display name:**
# MAGIC ```
# MAGIC Operação de transporte (workshop)
# MAGIC ```
# MAGIC 4. **Subtitle:**
# MAGIC ```
# MAGIC Domínio temporário do workshop Genie, com dados fictícios
# MAGIC ```
# MAGIC 5. **Description:**
# MAGIC ```
# MAGIC Domínio temporário usado no workshop de Genie Agents e camada semântica. Contém as Pages e a metric view do laboratório, todos com dados fictícios. Será removido ao final do workshop.
# MAGIC ```
# MAGIC 6. **Technical Contacts:** quem cria (ou o instrutor). **Business Contacts:** pode ficar vazio. **Icon:** qualquer um. Clique em **Create**.
# MAGIC 7. **Publicar (obrigatório):** abra o domínio › **Edit Sections** › **Publish**. Domínio em rascunho só aparece para os curadores.
# MAGIC 8. Opcional: para a turma **publicar** Pages, dê *MANAGE PAGES* ao grupo da turma no domínio. Para criar Pages em rascunho, não precisa.
# MAGIC 9. Preencha o campo **7** com `workshop_genie` e rode o setup: a checagem abaixo confirma o domínio e a criação de Page.
# MAGIC
# MAGIC **Depois do workshop:** *Discover › ⋮ › Manage Domains › ⋮ do domínio › Remove domain* (remove também os subdomínios; avisa se houver Pages).
# MAGIC A documentação não diz se a tag governada é apagada junto: confira em *Catalog › Governed tags* e apague `workshop_genie` se ela ficar.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Lab 2: checagem do ambiente (camada semântica)
# MAGIC Testa, com o **seu** usuário e o compute atual, cada recurso que o Lab 2 usa. Nada aqui interrompe o setup: o resultado é uma tabela com o status e a correção.
# MAGIC Para validar a turma, rode com um **usuário de teste do cliente (não admin)**. Itens que só a UI mostra (Genie One, botão *Create wiki*) ficam como ⚠️ *conferir na UI*.

# COMMAND ----------

if not APAGAR:
    # Definição oficial da metric view do Lab 2. O tutorial do Lab 2 usa este mesmo bloco: mantenha só aqui.
    YAML_MV = """version: 1.1
comment: "Indicadores oficiais da operação de transporte de gás: volume transportado e utilização da capacidade dos pontos de entrega ativos. Dados fictícios."
source: {medicao_diaria}
filter: ponto.status_ponto = 'ATIVO'
joins:
  - name: ponto
    source: {pontos_entrega}
    "on": source.ponto_entrega_id = ponto.ponto_entrega_id
    joins:
      - name: distribuidora
        source: {distribuidoras}
        "on": ponto.distribuidora_id = distribuidora.distribuidora_id
dimensions:
  - name: data_medicao
    expr: source.data_medicao
    display_name: Dia operacional
    synonyms: [dia, data]
  - name: mes
    expr: DATE_TRUNC('MONTH', source.data_medicao)
    display_name: Mês
  - name: ponto_entrega
    expr: ponto.nome_ponto
    display_name: Ponto de entrega
    synonyms: [city gate, estação de entrega]
  - name: uf
    expr: ponto.uf
    display_name: UF
    synonyms: [estado]
  - name: malha
    expr: ponto.malha
    display_name: Malha
    comment: "Malha de gasodutos. A Malha Nordeste é chamada internamente de polo Jandaia."
    synonyms: [polo, gasoduto]
  - name: distribuidora
    expr: ponto.distribuidora.nome_distribuidora
    display_name: Distribuidora
    synonyms: [cliente]
measures:
  - name: volume_transportado_mmm3
    expr: SUM(source.volume_mil_m3) / 1000
    display_name: Volume transportado (MMm³)
    comment: "Volume total entregue no período, em milhões de m³."
    synonyms: [volume entregue, volume total]
    format:
      type: number
      decimal_places:
        type: exact
        places: 2
  - name: volume_medio_diario_mmm3
    expr: SUM(source.volume_mil_m3) / 1000 / COUNT(DISTINCT source.data_medicao)
    display_name: Volume médio diário (MMm³/dia)
    comment: "Volume entregue por dia com medição, em MMm³/dia. Unidade padrão da operação."
    synonyms: [MMm³/dia, volume por dia]
    format:
      type: number
      decimal_places:
        type: exact
        places: 2
  - name: utilizacao_capacidade
    expr: SUM(source.volume_mil_m3) / SUM(ponto.capacidade_contratada_mil_m3_dia)
    display_name: Utilização da capacidade
    comment: "Volume entregue ÷ capacidade contratada no mesmo período (razão das somas). Acima de 90% nos últimos 7 dias = sobrecarga."
    synonyms: [utilização, ocupação da capacidade]
    format:
      type: percentage
      decimal_places:
        type: exact
        places: 1
"""

    MV = f"mv_operacao_transporte_{SUFIXO}"
    MV_TESTE = f"zz_checagem_mv_{SUFIXO}"
    checagem = []   # (item, status, detalhe, correção)


    def checar(item, correcao, fn):
        """Roda um teste; ✅ se passar, ❌ com a 1ª linha do erro se falhar. fn pode devolver (status, detalhe)."""
        try:
            r = fn()
            st, det = r if isinstance(r, tuple) else ("✅", r or "ok")
            checagem.append((item, st, det, "" if st == "✅" else correcao))
            return st == "✅"
        except Exception as e:
            checagem.append((item, "❌", str(e).strip().split("\n")[0][:300], correcao))
            return False


    def criar_mv(nome):
        yaml = YAML_MV.format(**{b: T(b) for b in BASE})
        spark.sql(f"CREATE OR REPLACE VIEW {FQ}.`{nome}` WITH METRICS LANGUAGE YAML AS $$\n{yaml}$$")
        r = spark.sql(f"""SELECT malha, MEASURE(utilizacao_capacidade) AS u FROM {FQ}.`{nome}`
                      WHERE data_medicao > (SELECT MAX(data_medicao) FROM {FQ}.`{N['medicao_diaria']}`) - INTERVAL 30 DAYS
                      GROUP BY malha ORDER BY malha""").collect()
        return "consulta com MEASURE() ok: " + ", ".join(f"{x['malha']} {x['u']:.1%}" for x in r)


    def certificar(nome):
        spark.sql(f"ALTER VIEW {FQ}.`{nome}` SET TAGS ('system.certification_status' = 'certified')")
        v = spark.sql(f"""SELECT tag_value FROM `{CATALOGO}`.information_schema.table_tags
                      WHERE schema_name = '{SCHEMA}' AND table_name = '{nome}' AND tag_name = 'system.certification_status'""").collect()
        assert v and v[0][0] == "certified", "a tag não ficou gravada"
        return "tag system.certification_status = certified"


    alvo = MV if dbutils.widgets.get("criar_mv") == "sim" else MV_TESTE
    ok_mv = checar("Metric view (criar e consultar)",
                   "Compute: serverless ou cluster DBR 17.3+ (o YAML usa display_name, synonyms e format; metric view básica pede 16.4+). Na UI do Lab 2 o SQL warehouse já atende. Permissão: USE SCHEMA + CREATE TABLE no schema e SELECT nas tabelas.",
                   lambda: criar_mv(alvo))
    if ok_mv:
        checar("Certificar (Assign certification)",
               "Peça ASSIGN na tag de sistema system.certification_status (e ser dono do objeto ou ter APPLY TAG). Sem isso, a Etapa 2 vira demo do instrutor.",
               lambda: certificar(alvo))
    if alvo == MV_TESTE:
        spark.sql(f"DROP VIEW IF EXISTS {FQ}.`{MV_TESTE}`")


    def listar_dominios():
        out, token = [], None
        for _ in range(50):
            r = w.api_client.do("GET", "/api/2.0/domains", query={"page_size": 100, **({"page_token": token} if token else {})})
            out += r.get("domains", []); token = r.get("next_page_token")
            if not token:
                break
        return out


    DOMINIO = dbutils.widgets.get("dominio").strip()
    dominios = []


    def checar_dominios():
        global dominios
        dominios = listar_dominios()
        if not dominios:
            return ("❌", "nenhum domínio visível")
        if not DOMINIO:
            return ("⚠️", f"{len(dominios)} domínios visíveis; informe o campo 7 para checar o domínio da turma e a criação de Page")
        d = next((x for x in dominios if DOMINIO.lower() in (x.get("tag_key", "").lower(), x.get("name", "").lower())), None)
        return ("✅", f"domínio '{d['tag_key']}' encontrado") if d else ("❌", f"domínio '{DOMINIO}' não encontrado entre {len(dominios)}")


    checar("Domínio da turma (Discover)",
           "Um curador (MANAGE DISCOVER) cria em Discover › Create › Create domain. Se faltar cota de tag policies, use um domínio existente ou um subdomínio.",
           checar_dominios)


    def checar_page():
        d = next((x for x in dominios if DOMINIO.lower() in (x.get("tag_key", "").lower(), x.get("name", "").lower())), None)
        if not d:
            return ("⚠️", "não testado (sem domínio da turma no campo 7)")
        pg = w.api_client.do("POST", "/api/2.0/knowledge/pages", body={
            "domain": d["name"], "display_name": f"zz checagem lab genie · {SUFIXO}", "description": "Teste automático do setup; apagado em seguida.",
            "body": "Teste automático do setup do laboratório.", "state": "DRAFT"})
        w.api_client.do("DELETE", f"/api/2.0/knowledge/{pg['name']}")
        return ("✅", "rascunho criado e apagado. Publicar exige MANAGE PAGES no domínio: confira na UI (botão Publish).")


    checar("Pages (criar rascunho no domínio)",
           "Peça ao curador MANAGE PAGES no domínio para a turma (ou o instrutor publica e a turma cria em rascunho).", checar_page)


    def checar_wiki():
        try:
            w.api_client.do("GET", f"/api/2.0/knowledge/tables/{T('pontos_entrega')}/page")
            return ("✅", "API de Wiki disponível (a tabela já tem Wiki)")
        except Exception as e:
            if "No page found" in str(e):
                return ("✅", "API de Wiki disponível (tabela ainda sem Wiki). Confira o botão Create wiki na aba Overview da tabela.")
            raise


    checar("Wiki da tabela (Beta, etapa opcional)",
           "Admin da conta habilita Wikis em Previews. Se não der, a Etapa 4 vira só o print do tutorial.", checar_wiki)
    checagem.append(("Genie One", "⚠️", "não há teste por API", "Abra o seletor de apps (canto superior direito) › Genie One. Se não aparecer: admin habilita (Enable Genie One)."))
    checagem.append(("Metric view no agente", "⚠️", "conferir na UI", "Agente › Configure › Resources › Knowledge › Add › Metric View (Etapa 5)."))

    cor = {"✅": "#e6f4ea", "⚠️": "#fff4e5", "❌": "#fde7e9"}
    linhas = "".join(f"<tr style='background:{cor[st]}'><td>{it}</td><td style='text-align:center'>{st}</td><td>{det}</td><td>{co}</td></tr>"
                     for it, st, det, co in checagem)
    displayHTML(f"""<div style="font-family:sans-serif"><h3 style="color:#1b3139">Lab 2: checagem do ambiente ({USUARIO})</h3>
<table style="border-collapse:collapse" border="1" cellpadding="6"><tr><th>Item</th><th>Status</th><th>Resultado</th><th>Correção</th></tr>{linhas}</table>
<p>{'Metric view gabarito criada: <code>' + CATALOGO + '.' + SCHEMA + '.' + MV + '</code>' if alvo == MV and ok_mv else 'A metric view de teste foi apagada; o participante cria a dele no Lab 2.'}</p></div>""")
else:
    print('Campo 5 = sim: checagem do Lab 2 não executada.')

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Opcional (instrutor): agente gabarito
# MAGIC Só roda se o campo **3** = `sim`. Cria, pela API pública de Genie Agents (`POST /api/2.0/genie/spaces`), um agente já curado com as **suas** tabelas, para conferência ou plano B. Se já existir com o mesmo título, é atualizado.

# COMMAND ----------

if CRIAR_AGENTE:
    import json, random, datetime

    # --- SQL warehouse
    wh_id = dbutils.widgets.get("warehouse_id").strip()
    if not wh_id:
        whs = list(w.warehouses.list())
        if not whs:
            raise Exception("Nenhum SQL warehouse visível. Informe o campo 4 ou peça CAN USE em um warehouse.")
        ordem = lambda x: (not bool(x.enable_serverless_compute), str(x.state) != "State.RUNNING")
        wh_id = sorted(whs, key=ordem)[0].id
    print("SQL warehouse:", wh_id)

    # --- pasta do agente
    nb = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
    pasta = nb.rsplit("/", 1)[0]
    if not pasta.startswith("/Workspace"):
        pasta = "/Workspace" + pasta
    print("Pasta do agente:", pasta)


    def novo_id():
        """UUID ordenado no tempo (formato da documentação da API)."""
        t = int((datetime.datetime.now() - datetime.datetime(1582, 10, 15)).total_seconds() * 1e7)
        return f"{(t & 0xFFFFFFFFFFFF0000) | (1 << 12) | ((t & 0xFFFF) >> 4):016x}{random.getrandbits(62) | 0x8000000000000000:016x}"


    ids = iter(sorted(novo_id() for _ in range(40)))
    sql = lambda s: [l + "\n" for l in s.strip().split("\n")[:-1]] + [s.strip().split("\n")[-1]]

    perguntas_exemplo = [
        "Qual foi o volume transportado na última semana, em MMm³/dia?",
        "Quais pontos de entrega estão acima de 90% da capacidade contratada?",
        "Quais ocorrências operacionais aconteceram na Bahia no último mês?",
    ]

    tabelas = [
        {"identifier": T("distribuidoras"),
         "description": ["Distribuidoras (clientes) que recebem o gás nos pontos de entrega."],
         "column_configs": [{"column_name": "nome_distribuidora", "enable_entity_matching": True, "synonyms": ["cliente", "distribuidora"]}]},
        {"identifier": T("medicao_diaria"),
         "description": ["Volume entregue por dia em cada ponto de entrega, em mil m³. Base para volume transportado."],
         "column_configs": [{"column_name": "data_medicao", "enable_format_assistance": True},
                            {"column_name": "origem_medicao", "enable_entity_matching": True},
                            {"column_name": "volume_mil_m3", "synonyms": ["volume entregue", "volume transportado", "vazão"]}]},
        {"identifier": T("ocorrencias_operacionais"),
         "description": ["Ocorrências operacionais nos pontos de entrega: manutenções, falhas de medição, restrições de pressão e paradas de cliente."],
         "column_configs": [{"column_name": "tipo_ocorrencia", "enable_entity_matching": True, "synonyms": ["evento", "tipo de evento"]}]},
        {"identifier": T("pontos_entrega"),
         "description": ["Cadastro dos pontos de entrega (city gates), com capacidade contratada e status."],
         "column_configs": [{"column_name": "malha", "enable_entity_matching": True, "synonyms": ["gasoduto", "malha de gasodutos"]},
                            {"column_name": "municipio", "enable_entity_matching": True, "synonyms": ["cidade"]},
                            {"column_name": "nome_ponto", "enable_entity_matching": True, "synonyms": ["city gate", "estação de entrega", "ponto de entrega"]},
                            {"column_name": "observacao_interna", "exclude": True},
                            {"column_name": "status_ponto", "enable_entity_matching": True},
                            {"column_name": "uf", "enable_entity_matching": True, "synonyms": ["estado"]}]},
    ]

    instrucoes_texto = """Você apoia a área de operação de transporte de gás natural. Responda em português do Brasil.
- Volumes estão em mil m³ na tabela medicao_diaria. Ao falar de volume transportado, apresente em MMm³/dia (milhões de m³ por dia): média diária = soma do volume_mil_m3 / 1000 / número de dias.
- "Última semana" = os últimos 7 dias com medição, terminando na data mais recente de medicao_diaria. "Último mês" = os últimos 30 dias com medição.
- Utilização da capacidade = volume médio diário do ponto / capacidade_contratada_mil_m3_dia.
- Considere apenas pontos com status_ponto = 'ATIVO', a não ser que a pergunta peça outro status.
- Arredonde volumes para 2 casas decimais e percentuais para 1 casa."""

    exemplos_sql = [
        {"question": ["Qual foi o volume transportado na última semana, em MMm³/dia?"],
         "sql": sql(f"""SELECT ROUND(SUM(m.volume_mil_m3) / 1000 / COUNT(DISTINCT m.data_medicao), 2) AS volume_medio_mmm3_dia
FROM {T('medicao_diaria')} m
JOIN {T('pontos_entrega')} p ON m.ponto_entrega_id = p.ponto_entrega_id
WHERE p.status_ponto = 'ATIVO'
  AND m.data_medicao > (SELECT MAX(data_medicao) FROM {T('medicao_diaria')}) - INTERVAL 7 DAYS""")},
        {"question": ["Volume transportado por ponto de entrega em um estado"],
         "sql": sql(f"""SELECT p.nome_ponto, ROUND(SUM(m.volume_mil_m3) / 1000 / COUNT(DISTINCT m.data_medicao), 2) AS volume_medio_mmm3_dia
FROM {T('medicao_diaria')} m
JOIN {T('pontos_entrega')} p ON m.ponto_entrega_id = p.ponto_entrega_id
WHERE p.uf = :uf
  AND p.status_ponto = 'ATIVO'
  AND m.data_medicao > (SELECT MAX(data_medicao) FROM {T('medicao_diaria')}) - INTERVAL 30 DAYS
GROUP BY p.nome_ponto
ORDER BY volume_medio_mmm3_dia DESC"""),
         "parameters": [{"name": "uf", "type_hint": "STRING", "description": ["Sigla do estado, por exemplo BA ou PE"],
                         "default_value": {"values": ["BA"]}}],
         "usage_guidance": ["Use quando a pergunta pedir volume por ponto de entrega ou city gate de um estado específico"]},
    ]

    benchmarks = [
        ("Qual foi o volume médio transportado nos últimos 7 dias, em MMm³/dia?", exemplos_sql[0]["sql"]),
        ("Quantos pontos de entrega ativos existem por malha?",
         sql(f"""SELECT malha, COUNT(*) AS pontos_ativos FROM {T('pontos_entrega')} WHERE status_ponto = 'ATIVO' GROUP BY malha ORDER BY malha""")),
        ("Qual distribuidora recebeu o maior volume nos últimos 30 dias?",
         sql(f"""SELECT d.nome_distribuidora, ROUND(SUM(m.volume_mil_m3) / 1000, 2) AS volume_mmm3
FROM {T('medicao_diaria')} m
JOIN {T('pontos_entrega')} p ON m.ponto_entrega_id = p.ponto_entrega_id
JOIN {T('distribuidoras')} d ON p.distribuidora_id = d.distribuidora_id
WHERE m.data_medicao > (SELECT MAX(data_medicao) FROM {T('medicao_diaria')}) - INTERVAL 30 DAYS
GROUP BY d.nome_distribuidora ORDER BY volume_mmm3 DESC LIMIT 1""")),
        ("Quantas ocorrências de cada tipo houve nos últimos 90 dias?",
         sql(f"""SELECT tipo_ocorrencia, COUNT(*) AS ocorrencias FROM {T('ocorrencias_operacionais')}
WHERE data_inicio >= current_date() - INTERVAL 90 DAYS GROUP BY tipo_ocorrencia ORDER BY ocorrencias DESC""")),
        ("Quais pontos de entrega estão em manutenção?",
         sql(f"""SELECT ponto_entrega_id, nome_ponto, uf FROM {T('pontos_entrega')} WHERE status_ponto = 'EM_MANUTENCAO' ORDER BY ponto_entrega_id""")),
    ]

    espaco = {
        "version": 2,
        "config": {"sample_questions": [{"id": next(ids), "question": [q]} for q in perguntas_exemplo]},
        "data_sources": {"tables": sorted(tabelas, key=lambda t: t["identifier"])},
        "instructions": {
            "text_instructions": [{"id": next(ids), "content": [instrucoes_texto]}],
            "example_question_sqls": [dict(id=next(ids), **e) for e in exemplos_sql],
            "join_specs": [
                {"id": next(ids), "left": {"identifier": T("medicao_diaria"), "alias": "medicao_diaria"},
                 "right": {"identifier": T("pontos_entrega"), "alias": "pontos_entrega"},
                 "sql": ["`medicao_diaria`.`ponto_entrega_id` = `pontos_entrega`.`ponto_entrega_id`", "--rt=FROM_RELATIONSHIP_TYPE_MANY_TO_ONE--"]},
                {"id": next(ids), "left": {"identifier": T("pontos_entrega"), "alias": "pontos_entrega"},
                 "right": {"identifier": T("distribuidoras"), "alias": "distribuidoras"},
                 "sql": ["`pontos_entrega`.`distribuidora_id` = `distribuidoras`.`distribuidora_id`", "--rt=FROM_RELATIONSHIP_TYPE_MANY_TO_ONE--"]},
                {"id": next(ids), "left": {"identifier": T("ocorrencias_operacionais"), "alias": "ocorrencias_operacionais"},
                 "right": {"identifier": T("pontos_entrega"), "alias": "pontos_entrega"},
                 "sql": ["`ocorrencias_operacionais`.`ponto_entrega_id` = `pontos_entrega`.`ponto_entrega_id`", "--rt=FROM_RELATIONSHIP_TYPE_MANY_TO_ONE--"]},
            ],
            "sql_snippets": {
                "filters": [{"id": next(ids), "sql": ["pontos_entrega.status_ponto = 'ATIVO'"], "display_name": "pontos ativos",
                             "synonyms": ["em operação", "pontos em operação"]}],
                "expressions": [{"id": next(ids), "alias": "mes_medicao", "sql": ["DATE_TRUNC('MONTH', medicao_diaria.data_medicao)"],
                                 "display_name": "mês da medição", "synonyms": ["mês"]}],
                "measures": [
                    {"id": next(ids), "alias": "volume_transportado_mmm3", "sql": ["SUM(medicao_diaria.volume_mil_m3) / 1000"],
                     "display_name": "volume transportado (MMm³)", "synonyms": ["volume transportado", "volume entregue"]},
                    {"id": next(ids), "alias": "volume_medio_diario_mmm3",
                     "sql": ["SUM(medicao_diaria.volume_mil_m3) / 1000 / COUNT(DISTINCT medicao_diaria.data_medicao)"],
                     "display_name": "volume médio diário (MMm³/dia)", "synonyms": ["MMm³/dia", "volume por dia"]},
                ],
            },
        },
        "benchmarks": {"questions": [{"id": next(ids), "question": [q], "answer": [{"format": "SQL", "content": s}]}
                                     for q, s in benchmarks]},
    }

    corpo = {
        "title": TITULO_AGENTE,
        "description": "Especialista em volume transportado, pontos de entrega e ocorrências operacionais (dados fictícios do laboratório).",
        "warehouse_id": wh_id,
        "serialized_space": json.dumps(espaco, ensure_ascii=False),
    }

    existente = [x for x in listar_agentes() if x.get("title") == TITULO_AGENTE]
    if existente:
        space_id = existente[0]["space_id"]
        w.api_client.do("PATCH", f"/api/2.0/genie/spaces/{space_id}", body=corpo)
        acao = "atualizado"
    else:
        space_id = w.api_client.do("POST", "/api/2.0/genie/spaces", body=dict(corpo, parent_path=pasta))["space_id"]
        acao = "criado"

    # metric view do Lab 2 (campo 6), se existir. Incluída a partir da definição que a API devolve:
    # enviada junto na criação, ela é descartada em silêncio (testado 2026-12-01).
    if spark.catalog.tableExists(f"{CATALOGO}.{SCHEMA}.{MV}"):
        atual = w.api_client.do("GET", f"/api/2.0/genie/spaces/{space_id}", query={"include_serialized_space": "true"})
        esp = json.loads(atual["serialized_space"])
        tabs = [t for t in esp["data_sources"]["tables"] if not t["identifier"].endswith("." + MV)]
        esp["data_sources"]["tables"] = sorted(tabs + [{"identifier": f"{CATALOGO}.{SCHEMA}.{MV}"}], key=lambda t: t["identifier"])
        w.api_client.do("PATCH", f"/api/2.0/genie/spaces/{space_id}", body=dict(corpo, serialized_space=json.dumps(esp, ensure_ascii=False)))
        print("Metric view incluída no agente:", MV)

    # host público do workspace (no cluster provisionado, w.config.host pode ser o endereço interno do plano de controle)
    try:
        host = "https://" + spark.conf.get("spark.databricks.workspaceUrl")
    except Exception:
        host = w.config.host.rstrip("/")
    url = f"{host}/genie/rooms/{space_id}"
    displayHTML(f"<p>Genie Agent <b>{acao}</b>: <a href='{url}' target='_blank'>{TITULO_AGENTE}</a> · space_id <code>{space_id}</code></p>")
else:
    print('Agente gabarito não solicitado (campo 3 = nao): nada a fazer.')

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Teste rápido do agente
# MAGIC Faz uma pergunta pela API de conversa e mostra a resposta, para confirmar que o agente responde com os dados do laboratório.

# COMMAND ----------

if CRIAR_AGENTE:
    import time

    msg = w.api_client.do("POST", f"/api/2.0/genie/spaces/{space_id}/start-conversation",
                          body={"content": "Qual foi o volume transportado na última semana, em MMm³/dia?"})
    conv, mid = msg["conversation_id"], msg["message_id"]
    for _ in range(60):
        m = w.api_client.do("GET", f"/api/2.0/genie/spaces/{space_id}/conversations/{conv}/messages/{mid}")
        if m.get("status") in ("COMPLETED", "FAILED", "CANCELLED"):
            break
        time.sleep(3)
    print("Status:", m.get("status"))
    for a in m.get("attachments", []) or []:
        if a.get("query"):
            print("SQL gerado:\n", a["query"].get("query"))
            res = w.api_client.do("GET", f"/api/2.0/genie/spaces/{space_id}/conversations/{conv}/messages/{mid}/attachments/{a['attachment_id']}/query-result")
            print("Resultado:", res.get("statement_response", {}).get("result", {}).get("data_array"))
        if a.get("text"):
            print("Texto:", a["text"].get("content"))
    assert m.get("status") == "COMPLETED", "O agente não respondeu; veja a mensagem acima."
else:
    print('Sem agente gabarito (campo 3 = nao): teste do agente não executado.')

# COMMAND ----------

# DBTITLE 1,Contagem de linhas - markdown
# MAGIC %md
# MAGIC ## 5. Contagem de linhas das tabelas criadas
# MAGIC Mostra quantas linhas tem cada uma das **suas** tabelas criadas pelo setup, para conferir que os dados foram carregados.

# COMMAND ----------

# DBTITLE 1,Contagem de linhas por tabela
if not APAGAR:
    contagens = [
        (b, T(b), spark.table(f"{FQ}.`{N[b]}`").count())
        for b in BASE
    ]
    display(spark.createDataFrame(contagens, "tabela_base STRING, tabela STRING, linhas LONG"))

# COMMAND ----------

# DBTITLE 1,Contagem de colunas por tabela
if not APAGAR:
    colunas = [
        (b, T(b), len(spark.table(f"{FQ}.`{N[b]}`").columns))
        for b in BASE
    ]
    # Exibe o número de colunas de cada tabela criada pelo setup
    display(spark.createDataFrame(colunas, "tabela_base STRING, tabela STRING, colunas INT"))
