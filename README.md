# Genie hands-on labs

Labs práticos de **Genie Agents** e da **camada semântica do Unity Catalog** na Databricks, com dados fictícios de transporte de gás natural.
O participante cria um agente **V0** só com tabelas, mede com um **benchmark** (que falha), faz a curadoria
(**Knowledge Store**, **exemplos** e **instruções**), e mede de novo (que passa).
No Lab 2, leva esse conhecimento para o Unity Catalog (**metric view**, **certificação**, **Pages** e **Wiki**) e confirma no Genie One que a empresa toda passou a responder igual.

| Lab | Conteúdo | Duração | Status |
|---|---|---|---|
| [Lab 1 · Genie Agent](labs/lab-1-genie-agent/) | V0 → benchmark 0/3 → curadoria → benchmark 3/3 | ~20 min | Pronto |
| [Lab 2 · Camada semântica](labs/lab-2-camada-semantica/) | Levar o que o agente sabe para o Unity Catalog: metric view, certificação, Pages, Wiki (opcional); validar no Genie One | ~25 min | Pronto |

## Começo rápido

1. Confira os [pré-requisitos](docs/pre-requisitos.md).
2. Importe [`setup/00-setup-dados.py`](setup/00-setup-dados.py) no workspace (*Workspace › Import*) e clique em **Run all**.
   Cada participante ganha 4 tabelas com o próprio sufixo (ex.: `pontos_entrega_maria_silva`).
3. Siga os labs em um dos formatos (Lab 1 e depois Lab 2):
   - **Notebook:** importe [`lab-1-genie-agent.ipynb`](labs/lab-1-genie-agent/lab-1-genie-agent.ipynb). Rode a célula *Configuração* (ou *Run all*): cada SQL e texto sai pronto com o seu catálogo, schema e sufixo.
   - **HTML:** baixe e abra [`lab-1-genie-agent.html`](labs/lab-1-genie-agent/lab-1-genie-agent.html) no navegador (sumário lateral, botão *Copiar* e campos no topo que preenchem os trechos com os seus valores).
   - **Lab 2:** [`lab-2-camada-semantica.ipynb`](labs/lab-2-camada-semantica/lab-2-camada-semantica.ipynb) ou [`lab-2-camada-semantica.html`](labs/lab-2-camada-semantica/lab-2-camada-semantica.html).

## Estrutura

```
setup/00-setup-dados.py        notebook de preparo (1 clique, sufixo por usuário, limpeza opcional)
labs/lab-1-genie-agent/        tutorial (.ipynb e .html), prints (img/) e gerador (build.py)
labs/lab-2-camada-semantica/   tutorial do Lab 2 (.ipynb e .html), prints (img/) e gerador (build.py)
docs/pre-requisitos.md         permissões, compute e recursos necessários
docs/guia-instrutor.md         checklist, tempos, cuidados na demo e limpeza
```

## Observações

- Todos os dados são **fictícios** e gerados de forma determinística pelo notebook de setup.
- Os prints foram capturados em um workspace de teste; nomes de usuário e de workspace mudam em cada ambiente.
- Recursos marcados como Beta ou Preview na documentação estão sinalizados no próprio lab.
