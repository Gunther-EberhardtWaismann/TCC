# RELOWISA: arquitetura em microsserviços (modelo C4)

O RELOWISA é formado por sete serviços atrás de um gateway. Cada serviço tem uma responsabilidade só e, quando tem dados, um banco só dele, e pode ser publicado, testado e reiniciado sem derrubar os outros. A plataforma não guarda dados pessoais (seção 12) e organiza os dados por Planta › Departamento › Família › Área › Máquina (seção 13). As conexões são sempre cifradas e conferidas (D28).

Os diagramas seguem o [modelo C4](https://c4model.com): nível 1 (contexto), nível 2 (contêineres), nível 3 (componentes), mais a dinâmica e a implantação. Estão em Mermaid com a notação e as cores do C4 (pessoa azul-escuro, sistema azul, contêiner azul-médio, componente azul-claro, externo cinza); o GitHub, o VS Code e o cloud provider DevOps desenham direto deste arquivo. As imagens em `img/` são as mesmas figuras, para apresentação.

Documentos relacionados: [Requisitos](REQUISITOS.md) · [Deploy](DEPLOY.md) · [Banco MySQL](MYSQL.md) · [Qualidade](QUALIDADE.md)

## 1. Visão geral

| Aspecto | Como é |
|---|---|
| Processos | Sete serviços, cada um com o próprio `wsgi.py` e imagem Docker, mais a biblioteca comum `shared/relowisa_shared` |
| Entrada | O **gateway** é a única entrada pública; os outros seis só aceitam chamadas internas assinadas |
| Banco | **Um banco por serviço com dados** (identity, planning, production, activity); cada serviço faz SQL só nas próprias tabelas e pede o resto ao dono pela API interna |
| Acesso | O gateway pede uma vez à Identidade os grupos do login e manda o **principal assinado** (HMAC-SHA256), sem dados da pessoa; cada serviço confere a assinatura e aplica as regras de acesso da biblioteca comum |
| Responsabilidades | Camadas separadas em todos os serviços: `api`, `services`, `domain`, `repositories`, `readers`, `presenters`, `clients`, `views` (seção 5) |
| Estado compartilhado | **Nenhum**: o estado de uma requisição fica no `environ` dela, os resultados voltam como objetos imutáveis e os caches do processo são objetos com trava criados na subida (seção 8) |
| Comentários | **Nenhum** comentário nem docstring em Python, templates, JavaScript e CSS; um teste automático confere |

## 2. Catálogo dos serviços

| Serviço | Responsabilidade | Telas e caminhos | Banco | Chama |
|---|---|---|---|---|
| **gateway** | Única entrada pública: arquivos estáticos, `/health`, HTTPS, identificação pelo cabeçalho do login, roteamento pelo caminho, cabeçalhos de segurança, registro de cada requisição | todos (repassa); recusa `/internal/*` com 404 | nenhum | identity, activity e o serviço do caminho |
| **identity** (Identidade) | Grupos, telas, filtros, plantas, departamentos, famílias e controladores MRP, permissões de importação, configurações, parâmetros do sistema, simulação de um grupo; lê só os grupos do login e entrega a política de acesso | `/admin/*` (menos os de outros serviços), `/plant`, `/departments` | `relowisa_identity` (11 tabelas) | activity, planning, production |
| **planning** (Planejamento) | Dados mestres, importações ERP, BoM, regra do material acabado, cálculo de kanban, distribuição, sequenciamento, programação (notas, caixas virtuais, recebimento), linha do tempo, indicador de necessidades | `/materials`, `/machines`, `/loops`, `/parameters`, `/calculations`, `/sequencing`, `/allocation`, `/timeline`, `/schedule/*`, `/bom`, `/stock`, `/requirements`, `/ERP-kanbans`, `/imports`, `/indicators/requirements`, `/admin/needs-families`, `/admin/finished-materials`, `/admin/schedule-*` e todo caminho que não é de outro serviço | `relowisa_planning` (52 tabelas) | identity, production |
| **production** (Produção) | Folhas de OEE, metas de peças, áreas, indicadores de produção, simulador de turnos, painel de TV e carrosséis de indicadores, histórico de OEE e apontamentos (ERP_MSEG) | `/oee/*`, `/areas`, `/indicators/*`, `/imports/oee-history`, `/imports/process-goals`, `/imports/confirmations`, `/admin/machine-processes`, `/admin/carousels` | `relowisa_production` (19 tabelas) | identity, planning |
| **activity** (Atividade) | Auditoria e log de execução (terminal), sem dados pessoais, e a retenção diária deles | `/audit`, `/admin/terminal` | `relowisa_activity` (2 tabelas) | identity |
| **assistant** (Assistente) | Rex: guias passo a passo em 4 idiomas e trechos da documentação; nada sai do programa | `/assistant` | nenhum | identity, planning, production |
| **portal** | Início, abas, sobre, idioma, página de erro, visão dos bancos e console SQL só de leitura (pergunta a cada serviço pelo próprio banco) | `/`, `/tabs`, `/about`, `/language`, `/error`, `/database`, `/query` | nenhum | identity, planning e os serviços com banco |

Todos os serviços mandam os seus eventos (requisições, erros, auditoria) para a Atividade, em lote e em segundo plano.

## 3. Nível 1: contexto do sistema


```mermaid
flowchart TB
  admin["<b>Super administrador</b><br/><i>[Pessoa]</i><br/>PCP / TI: grupos, configurações, banco"]:::person
  gestor["<b>Gestor de departamento ou família</b><br/><i>[Pessoa]</i><br/>Kanban, sequenciamento e programação"]:::person
  operador["<b>Operador</b><br/><i>[Pessoa]</i><br/>Folha de OEE, produzido e caixas"]:::person
  relowisa["<b>RELOWISA</b><br/><i>[Sistema]</i><br/>Dimensionamento de kanban, sequenciamento,<br/>programação e OEE, sem dados pessoais"]:::system
  entra["<b>Example Identity Provider</b><br/><i>[Sistema externo]</i><br/>Login e grupos de segurança"]:::ext
  ERP["<b>ERP</b><br/><i>[Sistema externo]</i><br/>Exportações em Excel: ERP_MD04, ERP_LQUA, ERP_MSEG,<br/>roteiros e listas de materiais"]:::ext
  admin -- "Administra [HTTPS]" --> relowisa
  gestor -- "Planeja e importa [HTTPS]" --> relowisa
  operador -- "Registra a produção [HTTPS]" --> relowisa
  relowisa -- "Autentica e lê só os grupos" --> entra
  ERP -. "Arquivos Excel<br/>carregados em Importações" .-> relowisa
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef system fill:#1168bd,stroke:#0b4884,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef component fill:#85bbf0,stroke:#5d82a8,color:#000
  classDef ext fill:#8a8a8a,stroke:#6b6b6b,color:#fff
```

## 4. Nível 2: contêineres


```mermaid
flowchart TB
  user["<b>Administradores, gestores e operadores</b><br/><i>[Pessoa]</i>"]:::person
  entra["<b>Example Identity Provider</b><br/><i>[Sistema externo]</i><br/>login e grupos de segurança"]:::ext
  subgraph b["RELOWISA [Sistema]"]
    js["<b>Scripts das telas</b><br/><i>[Contêiner: JavaScript no navegador]</i><br/>filtros, quadros, avisos"]:::container
    gw["<b>Gateway</b><br/><i>[Contêiner: Python WSGI, gunicorn]</i><br/>única entrada pública: lê os grupos do login,<br/>roteia pelo caminho e assina o principal"]:::container
    subgraph svc["Serviços internos"]
      idn["<b>Identidade</b><br/><i>[Contêiner: Bottle]</i><br/>grupos, telas, filtros, plantas,<br/>departamentos, simulação de grupo"]:::container
      pla["<b>Planejamento</b><br/><i>[Contêiner: Bottle]</i><br/>dados mestres, ERP, BoM,<br/>kanban, sequenciamento, caixas"]:::container
      pro["<b>Produção</b><br/><i>[Contêiner: Bottle]</i><br/>OEE, metas, áreas<br/>e indicadores"]:::container
      act["<b>Atividade</b><br/><i>[Contêiner: Bottle]</i><br/>auditoria e terminal<br/>sem dados pessoais"]:::container
      ast["<b>Assistente</b><br/><i>[Contêiner: Bottle]</i><br/>Rex: guias e<br/>documentação"]:::container
      por["<b>Portal</b><br/><i>[Contêiner: Bottle]</i><br/>início, abas, idioma,<br/>bancos e console SQL"]:::container
    end
    mysql[("<b>Servidor MySQL 8.4</b><br/><i>[Contêiner: managed relational database]</i><br/>um banco por serviço: identity, planning,<br/>production e activity")]:::container
  end
  user -- "Usa [navegador]" --> js
  js -- "Páginas e JSON [HTTPS]" --> gw
  entra -. "Cabeçalho do login [Easy Auth]" .-> gw
  gw -- "Requisição + principal assinado [HTTP, HMAC]" --> svc
  idn ~~~ ast
  por ~~~ act
  pla <-. "Referências e resumos [REST interno]" .-> pro
  idn --> mysql
  pla -- "Só as próprias tabelas [PyMySQL, TLS 3306]" --> mysql
  pro --> mysql
  act --> mysql
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef ext fill:#8a8a8a,stroke:#6b6b6b,color:#fff
  style b fill:none,stroke:#444,stroke-dasharray:6 4
  style svc fill:#f4f8fc,stroke:#5d82a8
```

## 5. Nível 3: componentes (exemplo: Planejamento)

Todos os serviços seguem as mesmas camadas; o Planejamento é o maior e tem todas. Cada camada tem uma responsabilidade e só conversa com as de baixo.


```mermaid
flowchart TB
  gw["<b>Gateway</b><br/><i>[Contêiner]</i>"]:::container
  subgraph pl["Serviço de Planejamento"]
    guard["<b>guarda</b><br/><i>[Componente: plugin da biblioteca comum]</i><br/>confere a assinatura, a origem<br/>e o acesso à tela"]:::component
    api["<b>api</b><br/><i>[Componente: *_routes.py]</i><br/>rotas HTTP: lê o pedido e devolve<br/>a página ou o JSON"]:::component
    views["<b>views</b><br/><i>[Componente: *.tpl]</i><br/>telas do serviço"]:::component
    services["<b>services</b><br/><i>[Componente]</i><br/>casos de uso: cálculo de kanban,<br/>distribuição, sequenciamento, importações"]:::component
    domain["<b>domain</b><br/><i>[Componente]</i><br/>regras puras, sem banco e sem HTTP<br/>(classes kanban, NPK, série dos componentes)"]:::component
    readers["<b>readers · presenters</b><br/><i>[Componente]</i><br/>leitura das planilhas ERP;<br/>dados prontos para as telas"]:::component
    repositories["<b>repositories</b><br/><i>[Componente]</i><br/>só o SQL das tabelas do serviço"]:::component
    clients["<b>clients</b><br/><i>[Componente]</i><br/>chamadas à Produção<br/>e à Identidade"]:::component
  end
  subgraph shared["Biblioteca comum"]
    security["<b>security</b><br/>principal, assinatura HMAC,<br/>regras de acesso, departamentos"]:::component
    web["<b>web · i18n</b><br/>moldura das páginas,<br/>traduções e datas"]:::component
    db["<b>db</b><br/>pool, TLS, tradução do SQL,<br/>carimbos de mudança"]:::component
    http["<b>http</b><br/>cliente interno assinado,<br/>registro dos serviços"]:::component
  end
  mysql[("<b>relowisa_planning</b><br/><i>[MySQL]</i>")]:::container
  pro["<b>Produção</b><br/><i>[Contêiner]</i>"]:::container
  gw -- "HTTP + principal assinado" --> guard
  guard --> api
  api --> views
  api --> services
  services --> domain
  services --> readers
  services --> repositories
  services --> clients
  guard --> security
  views --> web
  repositories --> db
  clients --> http
  db -- "PyMySQL, TLS 3306" --> mysql
  http -- "REST interno" --> pro
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef component fill:#85bbf0,stroke:#5d82a8,color:#000
  style pl fill:none,stroke:#444,stroke-dasharray:6 4
  style shared fill:#f4f8fc,stroke:#5d82a8
```

| Camada | Responsabilidade | Não faz | Módulos no Planejamento |
|---|---|---|---|
| `api` | Classes `*Routes` que registram as rotas, leem o pedido (formulário, arquivo, filtros) e devolvem a página ou o JSON | SQL, cálculo | 23 |
| `services` | Casos de uso: juntam repositórios, regras e clientes numa transação (`Database.writing()`) | HTML, leitura direta do pedido | 52 |
| `domain` | Regras puras do negócio (matemática do kanban, NPK, séries 3X/5X, tamanho nominal, montagem da BoM, caixas virtuais, código de barras) | Banco, HTTP, arquivos | 45 |
| `repositories` | O SQL das tabelas do próprio serviço, uma tabela ou um assunto por módulo | Regra de negócio | 33 |
| `readers` | Leitura e validação das planilhas (ERP, materiais, tempos de ciclo) | Gravar no banco | 7 |
| `presenters` | Transformar os resultados em dados prontos para a tela (selos, cartões, colunas) | SQL | 6 |
| `clients` | Chamadas a outros serviços pela API interna, com a resposta vazia combinada quando o outro serviço não responde | Regra de negócio | 2 |
| `views` | Templates `.tpl` do serviço (a moldura, o menu e os componentes comuns vêm da biblioteca) | Cálculo | 42 |

O `app.py` de cada serviço (no Planejamento, também o `container.py`) é a **raiz de composição**: cria o banco, os repositórios, os serviços e os clientes uma vez na subida e passa cada objeto para quem precisa dele pelo construtor. Nenhum módulo busca dependências em variáveis globais.

A biblioteca comum (`shared/relowisa_shared`) traz o que todos os serviços usam do mesmo jeito: `db` (interface do `sqlite3` sobre o PyMySQL, tradução do SQL, pool, TLS, carimbos de mudança), `security` (principal, política de acesso, departamentos, assinatura, origem), `http` (cliente interno assinado, registro dos endereços), `web` (moldura das páginas, guarda, formulários, gráficos SVG, erros), `i18n` (traduções nos 4 idiomas), `timekeeping` (fuso da planta, formato de data), `spreadsheets` (leitura e modelos de Excel), `events` (fila de eventos para a Atividade), `privacy` (máscara de e-mails) e `service` (montagem do app Bottle de cada serviço).

## 6. Comunicação entre os serviços

### 6.1 Roteamento no gateway

O gateway escolhe o serviço pelo caminho, na ordem da tabela (`services/gateway/gateway_service/routing.py`); a primeira regra que casa vence.

| Ordem | Caminho | Serviço |
|---|---|---|
| 1 | `/admin/needs-families...`, `/admin/schedule-boxes...`, `/admin/schedule-type...`, `/admin/finished-materials...` | planning |
| 2 | `/admin/machine-processes...`, `/admin/carousels...` | production |
| 3 | `/admin/terminal...` | activity |
| 4 | `/admin...`, `/plant` | identity |
| 5 | `/audit...` | activity |
| 6 | `/assistant...` | assistant |
| 7 | `/indicators/requirements` | planning |
| 8 | `/indicators...`, `/oee...`, `/areas...` | production |
| 9 | `/imports/oee-history`, `/imports/process-goals`, `/imports/confirmations` e os modelos dessas planilhas | production |
| 10 | `/`, `/tabs`, `/about`, `/error`, `/language`, `/query`, `/database` | portal |
| 11 | qualquer outro caminho | planning |

Um caminho que nenhum serviço conhece recebe 404 (conferido por `tests/integration/test_route_coverage.py`).

O próprio gateway responde `/static/*` (CSS, JavaScript, imagens e fontes da biblioteca comum, com cache), `/favicon.ico` e `/health` (texto `ok`, sem login e sem banco). No cloud provider, um pedido em HTTP recebe 301 para o mesmo endereço em HTTPS (menos `/health`). Se o serviço do caminho não responde, o gateway devolve a página "Service unavailable" com status 503 e registra a requisição.

### 6.2 Identidade e assinatura

1. O gateway monta a pergunta com o cabeçalho do login do Entra ID (`X-MS-CLIENT-PRINCIPAL`, quando a autenticação está ligada) e o cookie de simulação, e chama `POST /internal/principal` da Identidade. A Identidade lê do cabeçalho só as declarações de grupo (`claims.decode_principal`); nome, login e e-mail que o token também traz nunca são lidos. A resposta (grupos, papéis, permissões, departamentos e simulação) fica 15 s no gateway, por pergunta.
2. Antes de repassar, o gateway **remove** qualquer cabeçalho `X-Relowisa-*`, `X-MS-CLIENT-PRINCIPAL*` e `X-MS-TOKEN-*` que veio do navegador e acrescenta os `X-Forwarded-*`.
3. O principal vai em `X-Relowisa-Principal` (JSON em base64), com `X-Relowisa-Caller` (quem chama), `X-Relowisa-Timestamp` e `X-Relowisa-Signature`: o HMAC-SHA256 do método, do caminho com a consulta, do principal, de quem chama e do horário, com o segredo `RELOWISA_INTERNAL_SECRET`.
4. A guarda de cada serviço (`shared/relowisa_shared/web/guard.py`) recalcula a assinatura (comparação em tempo constante) e recusa diferença ou horário com mais de 5 min de diferença. Em `/internal/*` a recusa é 401; nas telas, uma requisição sem assinatura válida vira uma pessoa não identificada e recebe a página de login necessário. Depois a guarda aplica as regras de acesso: pedido de outro site (`Origin`), simulação só de leitura, tela permitida (nenhum, visualizar, editar), departamento, família e filtros por campo.
5. Um serviço que chama outro (por exemplo a Produção pedindo as referências ao Planejamento) assina do mesmo jeito, com o próprio nome em `X-Relowisa-Caller` e, quando a chamada é em nome de uma pessoa, com o principal dela.

Em contêineres separados, todos os serviços precisam do mesmo `RELOWISA_INTERNAL_SECRET`, e cada `wsgi.py` recusa subir sem ele. Num processo só, o segredo é gerado na subida.

Os testes `tests/unit/shared/test_signing.py` (a assinatura vale só para o próprio método, caminho, principal e serviço, por 5 min, e só com o mesmo segredo), `tests/unit/test_gateway_headers.py` (os cabeçalhos que o gateway remove) e `tests/integration/test_gateway_security.py` (`/internal/*` fechado no gateway, chamada interna sem assinatura válida recusada, cabeçalhos forjados no navegador sem efeito, cabeçalho do login aceito só com a autenticação do cloud provider ligada) conferem estes passos.

### 6.3 API interna

| Serviço | Endpoint | Quem chama | Para quê |
|---|---|---|---|
| identity | `POST /internal/principal` | gateway | Grupos, permissões e departamentos da requisição (sem dados da pessoa) |
| identity | `GET /internal/policy` | todos | Política de acesso (grupos, telas, filtros, importações, configurações, parâmetros do sistema, departamentos, famílias e controladores MRP) |
| planning | `GET /internal/reference/version`, `GET /internal/reference/data` | production | Versão e cópia das máquinas, dos materiais (com a série dos componentes e o OEE base) e da demanda mensal |
| planning, production | `GET /internal/families/<nome>` | os outros serviços | Mapas de família e departamento (máquina, material, loop, área, controladores) usados nas regras de acesso |
| planning | `GET /internal/machine-codes` | os outros serviços | Códigos das máquinas por família |
| planning | `GET /internal/summary` | portal | Números da página inicial |
| planning, production | `GET /internal/plant-usage`, `GET /internal/filter-options`, `GET` e `POST /internal/plant-links` | identity | Telas Plantas e Filtros da administração |
| planning | `POST /internal/groups/forget` | identity | Limpar as caixas de família de um grupo apagado |
| production | `GET /internal/oee/stats`, `GET /internal/oee/daily-history` | planning | OEE e puxada máxima por máquina para o cálculo e a distribuição |
| production | `GET /internal/imports/summary` | planning | Últimas cargas da Produção na página Importações |
| activity | `POST /internal/events` | todos | Eventos em lote (requisições, erros, auditoria) |
| activity | `GET /internal/audit/recent` | identity | Últimas alterações na administração |
| serviços com banco | `GET /internal/database`, `POST /internal/query` | portal | Visão do banco do serviço e consulta SQL só de leitura (super administrador) |

### 6.4 Caches e consistência

| O quê | Onde | Validade |
|---|---|---|
| Principal resolvido (grupos, permissões e departamentos) | gateway | 15 s por pergunta (cabeçalho do login e simulação) |
| Política de acesso | cada serviço | 5 s (`RELOWISA_POLICY_TTL`); a Identidade renova a dela na hora quando muda algo da administração; se a Identidade não responde, vale a última política lida |
| Mapas de família e departamento e códigos das máquinas | cada serviço | 10 s (`RELOWISA_MAPS_TTL`) |
| Cópia das máquinas, dos materiais, dos tempos de ciclo por MAE e da demanda mensal (`ref_machines`, `ref_materials`, `ref_cycle_times`, `ref_demand`, `ref_state`) | production | confere a versão no Planejamento a cada `RELOWISA_REFERENCE_TTL` s (padrão 5) e só copia quando a versão mudou; se o Planejamento não responde, fica a última cópia; a demanda de um ano só é trocada pela cópia nova do mesmo ano |
| Resultados pesados (cálculo, BoM, necessidades, série dos componentes, AAP, estatísticas de OEE) | cada serviço | até uma das tabelas usadas mudar (carimbos de mudança do `relowisa_shared.db`, que juntam os commits do processo e o `update_time` do MySQL); preparados em segundo plano na subida e depois de cada importação (`RELOWISA_WARMUP=0` desliga) |
| Parâmetros do sistema | cada serviço | chegam com a política: 5 s (`RELOWISA_POLICY_TTL`); a Identidade renova a dela na hora quando uma seção é salva ou restaurada; um valor guardado inválido vale o padrão |
| Carimbo do painel de TV (`/indicators/tv/stamp`) | production | calculado a cada pedido pelos carimbos de mudança das tabelas de OEE, metas, áreas, máquinas e processos, pela data da planta e pelos parâmetros `oee.*` e `tv.*`; resposta sem cache (`Cache-Control: no-store`) (seção 9.3) |
| Carimbo de um carrossel (`/indicators/carousel/<n>/stamp`) | production | o do painel de TV mais as tabelas `indicator_carousels` e `indicator_carousel_slides`; sem cache; o `data-shape` da página muda quando a estrutura do carrossel muda (seção 9.3) |

### 6.5 Quando um serviço não responde

As chamadas internas têm prazo de 30 s e cada cliente tem uma resposta vazia combinada, para que a tela abra com uma parte vazia em vez de um erro:

| Fora do ar | Efeito |
|---|---|
| identity | Ninguém é identificado: as telas pedem login (falha fechada, nada é liberado sem a Identidade) |
| planning | Suas telas respondem 503 pelo gateway; a Produção segue com a última cópia das referências |
| production | Suas telas respondem 503; o cálculo do Planejamento segue sem a OEE compilada e a página Importações mostra as cargas da Produção vazias |
| activity, assistant, portal | Só as próprias telas ficam fora; os eventos esperam na fila do processo que os gerou (até 20.000) e vão no próximo lote que a Atividade aceitar |

`tests/integration/test_gateway_security.py` derruba a Produção (as outras telas abrem e as da Produção respondem 503) e a Identidade (ninguém entra) e confere a volta ao normal.

## 7. Dados: um banco por serviço

Cada serviço com dados é dono das próprias tabelas e é o único que as lê e grava. Quando precisa de um dado de outro serviço, usa a API interna (seção 6.3). Na subida, cada serviço cria as tabelas e colunas que faltam no próprio banco (`schema.ensure`).

| Banco | Tabelas |
|---|---|
| `relowisa_identity` | `plants`, `app_groups`, `plant_links`, `screen_grants`, `filter_grants`, `import_grants`, `app_settings`, `directory_codes_seen`, `departments`, `families`, `mrp_controllers` |
| `relowisa_activity` | `audit_log`, `app_log` |
| `relowisa_production` | `areas`, `area_machines`, `oee_slot_templates`, `oee_reasons`, `oee_sheets`, `oee_rows`, `oee_items`, `machine_processes`, `production_import_log`, `oee_history`, `oee_history_imports`, `sap_confirmations`, `process_goals`, `indicator_carousels`, `indicator_carousel_slides`, `ref_machines`, `ref_materials`, `ref_cycle_times`, `ref_demand`, `ref_state` |
| `relowisa_planning` | dados mestres (`loops`, `machines`, `materials`, `material_cycle_times`, `capacity_parameters`, `holidays`, `pot_days`), ERP (`warehouse_stock`, `requirements`, `sap_pkhd`, `sap_pkps`, `sap_t001l`, `sap_pvbe`, `sap_mast`, `material_descriptions`), BoM e roteiros (`work_centers`, `material_task_lists`, `task_list_headers`, `task_list_nodes`, `operations`, `operation_components`, `bom_items`, `work_center_details`, `bom_links`, `material_operations`, `material_routings`, `bom_build`, `material_nominal_size`, `material_supply_area`), distribuição e sequenciamento (`material_allocation`, `material_machines`, `allocation_runs`, `devices`, `device_machines`, `npk_rules`, `machine_subcategories`, `machine_nominal_sizes`, `machine_setup_times`, `family_board`, `schedule_done`, `stock_limits`, `needs_families`, `needs_family_groups`), notas e caixas virtuais da programação (`schedule_notes`, `production_boxes`, `production_box_lines`, `production_box_items`, `production_box_notes`, `production_box_serials`) e controle (`planning_settings`, `import_log`, `import_jobs`, `sap_import_log`) |

Pontos de projeto:

- `app_settings` (Identidade) guarda só as configurações da administração (`admin.*`), entre elas os parâmetros do sistema que têm valor próprio (`admin.param.<seção>.<nome>`; o catálogo `shared/relowisa_shared/parameters/catalog.py` define o tipo, a faixa, a unidade, o padrão e as telas de cada um); as do planejamento (regra dos runners, ano da demanda, controladores liberados para caixas e para a coluna Tipo, regra do material acabado nas chaves `finished_*`) ficam em `planning_settings`.
- O registro de importações é de cada dono: `import_log` (Planejamento) e `production_import_log` (OEE, metas e apontamentos).
- O andamento das importações ERP em segundo plano fica em `import_jobs`, então qualquer thread ou réplica responde o status.
- `indicator_carousels` (nome, tempo de cada slide, ativo) e `indicator_carousel_slides` (carrossel, ordem, indicador, título, área, período, filtros de linha de produto, processo e máquina, tempo) guardam os carrosséis de indicadores.
- `ref_machines`, `ref_materials`, `ref_cycle_times`, `ref_demand` e `ref_state` são a cópia só de leitura das máquinas, dos materiais, dos tempos de ciclo por MAE e da demanda mensal do Planejamento dentro da Produção (seção 6.4).
- As linhas de cada caixa virtual ficam em `production_box_items` (caixa, material, descrição, data, tipo e peças); a cada subida, linhas de `production_box_lines` que ainda não estão lá são copiadas (`schema.copy_box_lines`).

Os nomes das tabelas não se repetem entre os serviços, então os quatro também podem ficar **num banco só** (modo compartilhado: todos os serviços com o mesmo `MYSQL_DATABASE`), o modo usado no managed web hosting platform; a regra de cada serviço tocar só nas próprias tabelas continua valendo. A ferramenta `python -m tools.database_split` copia as tabelas de um banco único para os bancos dos serviços ou prepara o modo compartilhado ([MYSQL.md](MYSQL.md)).

## 8. Regras do código

### 8.1 Uma responsabilidade por módulo

Cada módulo pertence a uma camada (seção 5) e trata de um assunto: uma rota não tem SQL, um repositório não tem regra de negócio, uma regra de domínio não abre banco nem lê o pedido HTTP, um template não calcula. Por exemplo, o indicador de necessidades tem sete módulos de regra em `domain/` (`needs_demand`, `needs_items`, `needs_limits`, `needs_layout`, `needs_filters`, `needs_pages`, `needs_family_rules`), os casos de uso `services/needs_report.py` e `services/needs_page.py` e a apresentação `presenters/needs_view.py`.

### 8.2 Sem estado compartilhado entre requisições

O gunicorn atende várias requisições ao mesmo tempo, em threads do mesmo processo. Um valor guardado num atributo de função, numa variável `global` ou num dicionário do módulo seria visto por todas as threads, e duas requisições simultâneas poderiam sobrescrever o valor uma da outra. Por isso:

| Regra | Como é feito |
|---|---|
| Nenhum atributo de função como estado | O resultado volta no `return`, como objeto imutável; por exemplo, `ConfirmationImport.save()` devolve um `ConfirmationImportResult` e `PieceGoals` devolve um `GoalImportResult` (os dois `@dataclass(frozen=True)`) |
| Nenhum `global` | Valores calculados uma vez (versão dos arquivos estáticos, traduções carregadas) ficam em objetos criados na subida (`AssetCatalog` com `Once`, `Translator`) |
| Nenhum dicionário, lista ou conjunto de módulo ou de classe que muda | Constantes são tuplas, `frozenset` ou `MappingProxyType` (só leitura); o andamento das importações fica na tabela `import_jobs` |
| Estado da requisição | Fica no `environ` da própria requisição (`relowisa.context`, `relowisa.session`, `relowisa.caller`), criado pela guarda a cada pedido |
| Caches e recursos do processo | Objetos com `threading.Lock` (pool de conexões, `TtlCache`, `PolicySource`, carimbos de mudança, fila de eventos, cópia das referências), criados na raiz de composição e passados pelo construtor |

### 8.3 Sem comentários

O código não tem comentários nem docstrings: os nomes de módulos, classes, funções e variáveis dizem o que fazem, e as regras de negócio estão nos testes e nesta documentação. Vale para Python, templates (`.tpl`), JavaScript e CSS.

### 8.4 Como as regras são conferidas

| Regra | Conferida por |
|---|---|
| Sem comentários e docstrings em Python | `tests/unit/test_code_rules.py` (lê os tokens e a árvore sintática de cada arquivo de `shared`, `services`, `tools` e `tests`) e Ruff `ERA` (código comentado) |
| Sem comentários em templates, JavaScript e CSS | `tests/unit/test_code_rules.py` |
| Sem atributo de função (também em atribuição múltipla, `for` e `with`), `global`, `setattr` em função nem dicionário, lista ou conjunto no nível do módulo ou da classe | `tests/unit/test_code_rules.py` |
| Sem `alert`, `confirm` e `prompt` do navegador | `tests/unit/test_code_rules.py` |
| Cada tabela tem um dono só e nenhum serviço faz SQL nas tabelas de outro | `tests/unit/test_table_ownership.py` (junta as tabelas que cada serviço cria e procura os nomes das tabelas dos outros serviços depois de `FROM`, `JOIN`, `INTO`, `UPDATE` e `TABLE` em todo texto do código de cada serviço e da biblioteca comum) e o job `compose` do CI, que sobe cada serviço com o próprio banco |
| Imports organizados, padrões perigosos, senhas fixas | Ruff (`pyproject.toml`) e Bandit, no CI |

## 9. Dinâmica

### 9.1 Uma requisição de tela


```mermaid
sequenceDiagram
  autonumber
  actor U as Pessoa
  participant G as Gateway
  participant I as Identidade
  participant S as Serviço do caminho<br/>(ex.: Planejamento)
  participant A as Atividade
  U->>G: GET /materials (com o cabeçalho do login do Entra ID)
  G->>I: POST /internal/principal (cabeçalho do login e simulação)
  I-->>G: grupos, permissões e departamentos, sem nome nem login (guardados 15 s no gateway)
  G->>S: GET /materials + principal + assinatura HMAC + horário
  S->>S: confere a assinatura e o horário (até 5 min), o acesso à tela e o departamento
  S-->>G: página HTML
  G-->>U: página com os cabeçalhos de segurança
  G-)A: evento da requisição (fila em segundo plano, lote a cada 2 s)
```

### 9.2 Do login aos grupos, sem dados pessoais

O login só serve para saber os grupos: o token do Entra ID traz nome, e-mail e grupos, mas a Identidade lê só os grupos, e nada da pessoa é gravado.


```mermaid
sequenceDiagram
  autonumber
  actor U as Pessoa
  participant E as Example Identity Provider
  participant G as Gateway
  participant I as Identidade
  participant M as relowisa_identity (MySQL)
  U->>E: login da Microsoft (autenticação do Web App)
  E-->>U: token com nome, e-mail e grupos
  U->>G: GET /schedule com o cabeçalho X-MS-CLIENT-PRINCIPAL
  G->>I: POST /internal/principal (cabeçalho do login e simulação)
  I->>I: lê só as declarações de grupo (Object ID ou nome)<br/>nome, login e e-mail não são lidos
  I->>M: política: grupos, telas, filtros, plantas e departamentos
  opt código de grupo do AD sem vínculo (até 40 por login, uma vez por dia)
    I->>M: grava só o código e o dia (directory_codes_seen)
  end
  I-->>G: principal com grupos, papéis, permissões e departamentos
  G->>G: assina o principal (HMAC) e guarda 15 s
```

### 9.3 Painel de TV ao vivo

O painel de TV fica aberto o dia inteiro e não recarrega a página: ele pergunta um carimbo pequeno no intervalo dos parâmetros (10 s no padrão) e só busca a página quando o carimbo muda, trocando apenas as regiões marcadas com `data-live` (números, medidores e gráfico). O filtro, a tela cheia e o tema ficam como estão.


```mermaid
sequenceDiagram
  autonumber
  participant T as Navegador da TV<br/>(tv.js)
  participant G as Gateway
  participant P as Produção
  participant M as relowisa_production (MySQL)
  actor O as Operador
  T->>G: GET /indicators/tv?view=production&process=… (uma vez)
  G->>P: pedido com o principal assinado
  P-->>T: painel com data-stamp e as regiões data-live
  loop a cada 10 s
    T->>G: GET /indicators/tv/stamp (no-store, redirect manual)
    G->>P: pedido com o principal assinado
    P->>M: carimbos de mudança das tabelas de OEE, metas, áreas, máquinas e processos
    P-->>T: {"stamp": "…"} (igual: nada muda na tela)
  end
  O->>G: POST /oee/<máquina>/<dia>/autosave
  G->>P: pedido com o principal assinado
  P->>M: grava a folha (o carimbo muda)
  T->>G: GET /indicators/tv/stamp
  P-->>T: carimbo novo
  T->>G: GET /indicators/tv?view=production&process=… (mesmo endereço)
  P-->>T: página nova
  T->>T: troca só as regiões data-live e o data-stamp<br/>filtro, tela cheia e tema ficam
  opt sessão de login vencida (redirecionamento ou 401)
    T->>T: recarrega a página para refazer o login (no máximo a cada 10 min)
  end
```

- **Carimbo:** `IndicatorPages.stamp` junta os carimbos de mudança do `relowisa_shared.db` (commits do processo e `update_time` do MySQL) das tabelas `oee_sheets`, `oee_rows`, `oee_items`, `oee_history`, `oee_history_imports`, `process_goals`, `machine_processes`, `areas`, `area_machines`, `ref_machines` e `ref_materials` com a data da planta, num SHA-256 de 20 caracteres; a resposta leva `Cache-Control: no-store`.
- **Atualização de qualquer forma:** a cada 5 minutos (a cada 60 s quando o carimbo vem vazio), além da virada do dia, que muda o carimbo.
- **Sem rede:** os números ficam, `#tv-live` passa a `data-state="off"` e as tentativas se espaçam (10, 20, 40 e 60 s); o evento `online` do navegador confere na hora.
- **Sessão vencida:** com `redirect: "manual"`, o redirecionamento do login do App Service chega como `opaqueredirect` (ou 401 sem principal) e o painel recarrega a página inteira uma vez, guardando o horário em `sessionStorage` para não repetir antes de 10 minutos.
- **Depois da troca:** o painel dispara `relowisa:content` com a raiz `#tv`, e os gráficos, dicas e medidores voltam a funcionar como numa troca parcial comum.

**Carrosséis.** A tela do carrossel (`/indicators/carousel/<n>`) usa o mesmo `tv.js`: a página traz todos os slides, cada um com a sua região `data-live` e o seu `data-seconds`, e o navegador mostra um de cada vez, com a barra de tempo, os pontos, os botões e as setas do teclado. O carimbo (`/indicators/carousel/<n>/stamp`) junta as tabelas do painel com `indicator_carousels` e `indicator_carousel_slides`; quando muda, a página nova é buscada e cada slide troca só a própria região, sem sair do slide atual. O `data-shape` é o resumo do carrossel e dos slides (nome, tempos, ordem, indicadores e filtros): se o da página nova for outro, a TV recarrega a página inteira. Os tempos de consulta, leitura completa, espera sem conexão, intervalo entre logins e ponteiro escondido vêm dos parâmetros (`data-every`, `data-renew`, `data-offline`, `data-relogin`, `data-idle`) e são copiados da página nova a cada troca, tanto no painel quanto no carrossel.

### 9.4 Simulação da retirada de um turno

O simulador não grava nada: cada abertura da página refaz a conta a partir dos apontamentos do período, e as marcações vão no endereço (`remove=<máquina>:<turno>` para os turnos retirados e `take=<máquina>:<turno>` para os que recebem as peças).


```mermaid
sequenceDiagram
  autonumber
  actor U as Supervisor
  participant G as Gateway
  participant P as Produção<br/>(ShiftSimulator)
  participant M as relowisa_production (MySQL)
  participant L as Planejamento
  U->>G: GET /indicators/shifts?from=…&to=…&process=…&remove=MACHINE-02:3
  G->>P: pedido com o principal assinado
  opt versão das referências mudou (conferida a cada 5 s)
    P->>L: GET /internal/reference/version e /internal/reference/data
    L-->>P: máquinas, materiais e demanda mensal do ano da demanda
    P->>M: troca ref_machines e ref_materials<br/>e troca ref_demand só do ano recebido
  end
  P->>M: apontamentos do período (folhas e histórico de OEE)<br/>em cache até as tabelas de OEE mudarem
  P->>M: metas de peças, OEE meta (ref_machines), demanda (ref_demand)<br/>e máquina de cada material
  P->>P: por processo, máquina e turno: capacidade no OEE limite e folga
  P->>P: peças dos turnos marcados para os outros turnos do processo,<br/>na proporção da folga (o que sobra é déficit)
  P-->>U: um bloco por processo (nada é gravado)
```

- **Agrupamento:** `shift_simulation.records` junta os fatos do `FactCollector` (os mesmos dos indicadores de produção) por processo, máquina e turno: dias trabalhados, peças boas, peças a 100 %, as peças boas que têm tempo de ciclo, as peças por material e o ritmo do turno (minutos por peça a 100 %, pelo tempo de ciclo da MAE: `ref_cycle_times`, senão `ref_materials`); o resultado fica em `database.memo("shifts.records")` até uma das tabelas de OEE mudar.
- **OEE limite:** `shift_simulation.reference`: o valor digitado na tela (1 a 100 %), senão o maior entre `shifts.reference_oee` (85 % no padrão) e `ref_machines.oee_base` da máquina.
- **Distribuição:** `shift_simulation.plan` percorre os turnos retirados na ordem do processo, da máquina e do turno; cada um divide as suas peças, material por material, pelos turnos aptos (mesmo processo, não retirado, com turno e com tempo de ciclo; num processo com turnos marcados em *Recebe peças*, só os marcados; sem marcação, de outra máquina no modo `others`) na proporção da folga que ainda resta, e a folga usada sai da conta para o próximo turno retirado. A folga é medida nas peças do próprio turno; cada peça recebida custa o tempo de ciclo dela na MAE que recebe dividido pelo ritmo do turno (`shift_simulation.piece_cost`). Um material com tempo de ciclo por MAE não vai para uma MAE sem tempo para ele que também não o fez no período; sem MAE apta, as peças entram no déficit como peças que nenhuma outra MAE faz.
- **Por dia produtivo:** `shift_simulation.summary` divide pelos dias com produção no processo; a demanda de cada mês é dividida pelos dias com produção ou pelos dias com meta, o que for maior, e entram só os meses com algum dia.

## 10. Implantação

A forma de publicar é configuração: os mesmos serviços rodam num processo só (managed web hosting platform, servidor de desenvolvimento) ou em contêineres separados (Docker Compose, container hosting platform). Passo a passo em [DEPLOY.md](DEPLOY.md).

### 10.1 managed web hosting platform (um processo)

No Web App do App Service (demo-production e demo-development), com publicação por zip, o `wsgi.py` da raiz monta os sete serviços num processo gunicorn (`tools/web_app`): o gateway recebe as requisições e chama os outros serviços por WSGI dentro do processo, com o mesmo principal assinado, a mesma API interna e as mesmas regras de acesso; o terminal da administração registra a saída do processo inteiro. Todos os serviços usam o banco do Web App (`demo_production` ou `demo_development`) no modo compartilhado.

```mermaid
flowchart TB
  user["<b>Navegador</b><br/><i>[Pessoa]</i>"]:::person
  subgraph azure["cloud provider · Brazil South"]
    subgraph app["App Service · Web App Linux"]
      easy["<b>Autenticação do App Service</b><br/>Entra ID, tenant único,<br/>login exigido"]:::ext
      proc["<b>gunicorn · 1 processo, 8 threads</b><br/><i>wsgi.py → tools/web_app</i><br/>gateway + identity + planning + production<br/>+ activity + assistant + portal"]:::container
    end
    kv["<b>Key Vault</b><br/>senha do MySQL<br/>(identidade gerenciada)"]:::ext
    fw["<b>Firewall do servidor MySQL</b><br/>só os IPs de saída do Web App"]:::link
    subgraph db["managed relational database"]
      mysql[("<b>MySQL 8.4</b><br/>demo_production · demo_development<br/>(modo compartilhado)")]:::container
    end
  end
  user -- "HTTPS (TLS 1.2+)" --> easy
  easy -- "cabeçalho do login" --> proc
  kv -. "referência @Microsoft.KeyVault" .-> proc
  proc -- "TLS 3306" --> fw
  fw --> mysql
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef ext fill:#8a8a8a,stroke:#6b6b6b,color:#fff
  classDef link fill:#fff,stroke:#1168bd,color:#000,stroke-dasharray:5 3
  style azure fill:#eef5fc,stroke:#1168bd
  style app fill:#fff,stroke:#1168bd
  style db fill:#fff,stroke:#1168bd
```

`tests/integration/test_web_app_entry.py` carrega o `wsgi.py` da raiz e confere que os seis serviços ficam registrados dentro do processo atrás do gateway, que a saída do processo vai para o terminal, que as telas principais abrem, que a API interna continua fechada pelo gateway e que o `gunicorn.conf.py` traz a porta, as threads, o prazo e o limite dos cabeçalhos.

### 10.2 Contêineres (container hosting platform)

Cada serviço é uma imagem do mesmo `Dockerfile` (argumento `SERVICE`), publicada num container image registry e executada no **container hosting platform**: o gateway com entrada externa e a autenticação integrada do Entra ID, os outros seis com entrada interna na porta 8000, cada serviço com dados no seu banco e com o seu usuário.


```mermaid
flowchart TB
  user["<b>Navegador</b><br/><i>[Pessoa]</i>"]:::person
  subgraph azure["cloud provider · Brazil South"]
    subgraph env["container hosting platform"]
      gw["<b>relowisa-gateway</b><br/><i>[entrada externa HTTPS, 1 réplica]</i><br/>autenticação integrada com o Entra ID"]:::container
      svcs["<b>relowisa-identity · relowisa-planning · relowisa-production<br/>relowisa-activity · relowisa-assistant · relowisa-portal</b><br/><i>[entrada interna, porta 8000, 1 réplica cada]</i>"]:::container
    end
    acr["<b>container image registry</b><br/>imagens relowisa/&lt;serviço&gt;"]:::ext
    kv["<b>Segredos</b><br/>senhas do MySQL e<br/>RELOWISA_INTERNAL_SECRET"]:::ext
    fw["<b>Firewall do servidor MySQL</b><br/>só o IP de saída do ambiente"]:::link
    subgraph db["managed relational database"]
      mysql[("<b>MySQL 8.4</b><br/>demo_production_identity · demo_production_planning<br/>demo_production_production · demo_production_activity")]:::container
    end
  end
  user -- "HTTPS" --> gw
  gw -- "HTTP interno + principal assinado" --> svcs
  svcs -- "TLS 3306" --> fw
  fw --> mysql
  acr -. "imagens" .-> env
  kv -. "variáveis secretas" .-> env
  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef ext fill:#8a8a8a,stroke:#6b6b6b,color:#fff
  classDef link fill:#fff,stroke:#1168bd,color:#000,stroke-dasharray:5 3
  style azure fill:#eef5fc,stroke:#1168bd
  style env fill:#fff,stroke:#1168bd
  style db fill:#fff,stroke:#1168bd
```

| Aspecto | Web App (10.1) | Container Apps (10.2) |
|---|---|---|
| Processos | Um processo gunicorn (1 worker, 8 threads) com os sete | Um contêiner por serviço |
| Chamadas internas | WSGI dentro do processo, com o principal assinado | HTTP interno com o principal assinado |
| Segredo das assinaturas | Gerado na subida do processo | `RELOWISA_INTERNAL_SECRET`, o mesmo em todos |
| Bancos | O banco do Web App, no modo compartilhado | Um por serviço com dados |
| Publicação e escala | Zip pelo Deployment Center; os sete escalam e reiniciam juntos | Imagens no registro; cada serviço escala e reinicia sozinho |
| Comando | `gunicorn -c gunicorn.conf.py wsgi:app` na raiz | `gunicorn -c gunicorn.conf.py wsgi:app` na pasta do serviço |

### 10.3 Local

| Forma | Comando | Para quê |
|---|---|---|
| Docker Compose | `cp .env.example .env` e `docker compose up -d --build` | Os sete serviços em contêineres separados e um MySQL 8.4 com os quatro bancos (`deploy/mysql/init.sql`); `http://localhost:8000` |
| Servidor de desenvolvimento | `python -m tools.dev_server` | Os sete serviços num processo só, chamando uns aos outros por WSGI, sem rede (mesmo código, mesmas assinaturas); útil no Windows e para depurar |

## 11. Decisões de arquitetura

| # | Decisão | Motivo | Consequência |
|---|---|---|---|
| D1 | Banco no **managed relational database** (servidor flexível), **um banco e um usuário por serviço com dados** | Cada serviço é dono dos seus dados e pode mudar o próprio esquema sem afetar os outros; backups e restauração a um ponto no tempo do cloud provider | Quatro bancos e quatro usuários por ambiente em contêineres; o que junta dados de dois serviços passa pela API interna |
| D2 | Camada **`relowisa_shared.db`** com a interface do `sqlite3` e **tradução do SQL** | Os repositórios escrevem um SQL simples e portável, e a camada cuida das diferenças do MySQL num lugar só, com testes | Construções novas de SQL precisam estar na tradução (testes em `tests/unit/shared` e a suíte inteira no MySQL na CI) |
| D3 | Ordenação **`utf8mb4_0900_as_cs`** e `LIKE` sem diferenciar maiúsculas | `=` e `UNIQUE` diferenciam maiúsculas (códigos ERP), `LIKE` não (buscas) | Comparações sem diferenciar maiúsculas usam `COLLATE NOCASE` (traduzido) |
| D4 | Colunas de texto com chave viram `VARCHAR(255)` (menos quando a chave tem mais de 3 colunas), as outras `LONGTEXT`; datas como texto `AAAA-MM-DD` | O InnoDB limita a chave a 3072 bytes; datas em texto ordenam e comparam igual nas consultas | Um valor de chave mais longo que a coluna é recusado pelo MySQL (modo estrito), com o erro na tela |
| D5 | **Gateway** como única entrada pública, roteando pelo caminho | Um lugar só para login, HTTPS, arquivos estáticos, cabeçalhos de segurança e registro das requisições | O gateway precisa estar no ar para tudo; ele não tem banco nem regra de negócio, então sobe em segundos |
| D6 | **Principal assinado com HMAC-SHA256** em vez de cada serviço ler o cabeçalho do login | Só o gateway confia no cabeçalho do Entra ID; um serviço interno não aceita pedido sem assinatura nem assinatura velha (5 min) | Em contêineres, o mesmo `RELOWISA_INTERNAL_SECRET` em todos os serviços; trocar o segredo exige reiniciar todos juntos |
| D7 | Comunicação **síncrona por HTTP e JSON** (API interna) com respostas vazias combinadas, e eventos de atividade numa fila assíncrona | Sem um serviço de mensageria para operar; as telas abrem mesmo com um serviço parado | Um serviço fora deixa partes vazias nas telas dos outros; os eventos na fila de um processo que cai antes do lote se perdem |
| D8 | **Cópia só de leitura** das máquinas e dos materiais do Planejamento na Produção, atualizada pela versão | As folhas de OEE e os indicadores usam esses dados em quase toda tela; ler pela rede a cada consulta seria lento | Até 5 s de atraso depois de mudar uma máquina ou um material; a cópia só é refeita quando a versão muda |
| D9 | **Biblioteca comum** no mesmo repositório (`shared/relowisa_shared`), copiada em cada imagem | Segurança, tradução do SQL, traduções e moldura das telas iguais em todos os serviços, sem duplicar código | Uma mudança na biblioteca exige reconstruir as imagens de todos os serviços (o job `compose` do CI sobe todos juntos) |
| D10 | **Um repositório e um `Dockerfile`** com o argumento `SERVICE` | Uma versão do sistema é um commit; cada imagem leva só a biblioteca e o próprio serviço e instala só as bibliotecas que ele usa | Os serviços são publicados com a mesma etiqueta de versão |
| D11 | **Regras de código conferidas por teste** (sem comentários, sem estado compartilhado) | A regra vale para todo código novo, não só na revisão | Um comentário ou um dicionário de módulo que muda deixa o CI vermelho |
| D12 | **Uma réplica por serviço**, gunicorn com 1 processo e 8 threads | Os caches do processo ficam coerentes e a retenção diária roda uma vez | Para mais carga, aumentar as threads (`RELOWISA_THREADS`); mais réplicas funcionam (caches curtos, andamento das importações no banco), mas cada uma faz o próprio aquecimento dos caches |
| D13 | **A forma de publicar é configuração**: os mesmos serviços em contêineres separados ou num processo só | O Web App funciona com publicação por zip, sem registro de contêineres nem mudança de rede; a separação dos serviços está no código, nos bancos lógicos e nos testes, não no jeito de publicar | No Web App os serviços escalam e reiniciam juntos e dividem o banco; para contêineres, segue-se a seção 4 do [DEPLOY.md](DEPLOY.md) e a divisão dos bancos ([MYSQL.md](MYSQL.md)) |
| D14 | **Número de série das caixas reservado numa tabela contadora por ano** (`production_box_serials`), dentro da mesma transação que grava as caixas, com índice único em `production_boxes.serial` | O `UPDATE` da linha do ano trava a linha até o fim da transação, então duas pessoas criando caixas ao mesmo tempo recebem faixas diferentes; o restante de cada linha é relido depois da trava | Um número cancelado nunca volta; a sequência pode ter saltos (caixas canceladas), o que é esperado num número de série |
| D15 | **Notas presas ao material e à data da demanda** (`schedule_notes`), não à linha calculada da Programação | A Programação e a Linha do tempo mostram a mesma demanda de formas diferentes; a chave material + data existe nas duas e continua valendo depois de uma nova importação da ERP_MD04 | A linha de montagem e a de exportação do mesmo dia dividem as notas; o tipo A/E fica gravado em cada nota para mostrar de onde ela veio |
| D16 | **Código de barras Code 128 gerado no servidor como SVG** (`domain/code128.py`) | Nenhuma biblioteca nem serviço externo; a etiqueta imprime igual em qualquer navegador e o leitor de código de barras funciona como teclado no campo de busca | O código B aceita qualquer caractere ASCII visível; a tabela de padrões é conferida por `tests/unit/planning/test_code128.py` |
| D17 | **Saldo pela BoM descendente**: a partir do material acabado, a posição desce pelos componentes da lista técnica (`stock_flow.descend`) e soma só os que a descrição indica tratado ou pré-usinado, até 2 níveis | Só materiais acabados viram cartão, e o estoque dos semiacabados abaixo deles já cobre parte da demanda; a descrição é o mesmo critério de WIP que separa os cartões | A Distribuição nas máquinas, o Sequenciamento e o indicador de Necessidades leem o mesmo saldo do cálculo; um componente usado por vários acabados do mesmo cálculo tem o estoque dividido igualmente |
| D18 | **Linhas da caixa com o material** (`production_box_items`: caixa, material, descrição, data, tipo e peças) | Uma caixa pode levar vários materiais, então o material fica em cada linha; o restante de cada linha da programação soma o já encaixotado por material, data e tipo | A coluna `material` de `production_boxes` guarda os materiais da caixa separados por vírgula, para a busca por material |
| D19 | **Códigos de grupos do AD sem vínculo guardados pela Identidade** a partir do login (`directory_codes_seen`: só o código e o último dia, até 40 por login) | O login do cloud provider manda o Object ID dos grupos, e ler o nome de um grupo pelo Microsoft Graph pede uma permissão com consentimento de administrador do diretório; guardar o código que chega deixa o administrador ligar o grupo com um clique | A gravação acontece no máximo uma vez por dia por código, então não pesa nas requisições; o vínculo grava o código no campo `entra_id` do grupo, e o cache de 15 s do gateway faz o acesso chegar sem novo login |
| D20 | **Liberação por controlador MRP como lista em `planning_settings`, com "nunca salvo = todos"** (`domain/controller_switches.py`, `services/schedule_switches.py`) | Não precisa de tabela nova, e quem não salvar a aba usa todos os controladores | A tela só esconde as abas; quem decide é o servidor: criar, cancelar, etiqueta, receber e desfazer conferem o controlador da caixa, e o Recebimento filtra as caixas pelos controladores liberados |
| D21 | **Cálculo da folha de OEE também no navegador** (`static/js/oee.js`, com os tempos de ciclo da página e marcações `data-out`) e o servidor como referência no salvamento | O operador vê o resultado na hora, sem esperar o salvamento automático, e a resposta do servidor corrige a tela e traz tempos de ciclo novos | As fórmulas existem em Python e em JavaScript; testes dos dois lados conferem os mesmos números. As marcações da folha são separadas das de filtro dos gráficos (`data-f`) |
| D22 | **OEE base copiado para a Produção** pela cópia das máquinas (`ref_machines.oee_base`) | A Produção não lê tabelas do Planejamento (um dono por tabela); a versão da cópia é um hash das linhas, então qualquer mudança refaz a cópia | A meta muda nos indicadores alguns segundos depois de editada no cadastro (o tempo de `RELOWISA_REFERENCE_TTL`) |
| D23 | **Gráficos e medidores desenhados no servidor em SVG** (`relowisa_shared/web/charts.py`: `stacked_svg`, `dial_svg`, `pieces_dial_svg`) | Sem biblioteca de gráficos no navegador; o desenho chega pronto também na troca parcial da página e já traduzido, e a dica e o filtro usam os atributos `data-tip` e `data-f` | A posição dos números em relação à linha da meta é calculada em Python (`_clear_of`) e conferida nos testes de unidade |
| D24 | **Abas dos indicadores na barra do topo, com a segunda linha decidida no navegador** (`partials/ind_tabs.tpl` incluído pelo `layout.tpl` e `static/js/toptabs.js`) | As abas ficam fora da área trocada na atualização parcial e liberam o alto da página para os medidores; a conta usa a largura real das abas e da barra, que o CSS sozinho não conhece | A segunda linha aumenta a variável `--top` (classe `tabs-below` no `html`), que posiciona o conteúdo e os elementos fixos; sem JavaScript as abas ficam numa linha só |
| D25 | **Notas da caixa lidas das notas das linhas, sem cópia** (`BoxNotes.of_box` com `line_notes_repository.of_lines`; só `GET /<id>/notes` nas abas de caixas) | A nota fica num lugar só, a linha do material na Programação, e aparece na hora em todas as caixas daquela linha | A consulta filtra pelo material (índice `idx_schedule_notes_line`) e confere a data no Python |
| D26 | **Nenhum dado pessoal: autorização só por grupo do AD**, com conferência a cada subida (`forget_people` no `schema.py` de cada serviço com banco) | Para decidir o que alguém pode fazer bastam os grupos do Entra ID; sem nome, login, e-mail ou EDV guardados não há dado pessoal para vazar, informar ou apagar (LGPD), o que reduz o escopo da avaliação de impacto (DPIA) | Não há tela de usuários nem permissão por pessoa, e a simulação é por grupo; notas, caixas e marcas não dizem quem fez, então quem pode alterar a tela pode alterar ou apagar o que outro fez; o texto livre das notas é o único lugar onde alguém pode digitar um nome |
| D27 | **Departamento como dado, calculado igual em todos os serviços** (`relowisa_shared.security.departments.DepartmentView`, a partir do principal, da política da Identidade e dos mapas de família) | Um departamento, uma família ou um controlador novo entram só por cadastro; a regra do departamento de cada registro fica num lugar só, e os filtros vão para o SQL de cada repositório sem um serviço ler as tabelas de outro (D1) | Cada consulta de tela recebe os filtros do departamento (`Actor.scope_sql` e os `DepartmentView.*_sql`) e o gateway troca nos filtros da URL os valores de outro departamento; registros sem vínculo ficam no departamento padrão; uma mudança de cadastro vale em até 5 a 10 s e uma mudança de grupo em até 15 s; uma tela nova sem filtro é pega pelo teste que abre todas as telas do menu como membro de outro departamento |
| D28 | **Criptografia em trânsito obrigatória e conferida; em repouso, a do cloud provider** (HTTP → HTTPS no gateway; TLS com certificado e nome conferidos e `Ssl_version` conferido em cada conexão nova; sem criptografia por campo) | O managed relational database cifra disco, backups e logs com AES-256, sempre ligado; cifrar campos na aplicação pediria gerenciar chaves e tiraria a busca, a ordenação e as somas do SQL, e não há dado pessoal | Uma conexão sem TLS é recusada mesmo que o servidor aceite; no cloud provider `MYSQL_SSL=0` não vale; `MYSQL_SSL_CA` vai como `ssl_ca` ao PyMySQL; *Administração › Banco de dados* mostra o estado; quem entra no banco com um usuário MySQL ainda lê os dados, que ficam protegidos pelo firewall, pelo usuário por serviço e pela senha (guardada no Key Vault) |
| D29 | **Regra do material acabado como dados em `planning_settings`** (chaves `finished_*`, `domain/finished_rule.py`, tela *Administração › Material acabado*) | O que é material acabado muda com a planta e com materiais especiais; o superadministrador muda a regra sem publicar código | Cálculos, Sequenciamento, Distribuição, Linha do tempo e Programação leem a regra salva; a regra entra na impressão digital da distribuição, que é refeita; sem regra salva vale `finished_rule.DEFAULT` (prefixos 90 e 91); a validação recusa expressões que pegariam qualquer código |
| D30 | **Painel de TV por consulta curta de um carimbo** (`/indicators/tv/stamp` a cada 10 s) **e troca só das regiões `data-live`** (`static/js/tv.js`) | Funciona atrás da autenticação do App Service e de qualquer proxy, sem conexão aberta por 24 h nem infraestrutura nova; o carimbo usa os carimbos de mudança que já existem e custa pouco | Até cerca de 10 s entre o apontamento e a TV; a página só é buscada quando o carimbo muda (ou a cada 5 min); a sessão vencida aparece como redirecionamento e o painel recarrega a página para refazer o login |
| D31 | **Gráfico por processo desenhado no servidor** (`charts.grouped_svg`): de 2 a 6 processos, uma barra de peças boas, uma de não conformes e uma linha de meta por processo, com a cor fixa pela posição (`PROCESS_SLOTS`) | Metas de processos diferentes não se somam, e a soma escondia o processo atrasado | Acima de 6 processos o gráfico volta à soma, com a maior meta do dia e um aviso; o laranja fica só para as não conformes |
| D32 | **Parâmetros do sistema como dados, com um catálogo tipado** (`relowisa_shared.parameters`: seção, tipo, faixa, unidade, padrão e telas de cada parâmetro; valores mudados em `app_settings` da Identidade, chaves `admin.param.*`; tela *Administração › Parâmetros do sistema*) | Limites, prazos, listas e palavras de negócio mudam com a planta e não devem exigir uma versão nova; um catálogo único dá a validação, a tela, a tradução e o padrão no mesmo lugar | Cada serviço lê os valores da política que já recebe da Identidade (sem chamada nova, em até 5 s); um valor guardado inválido vale o padrão; as regras entre campos ficam na seção; segredos, conexão, TLS, login e infraestrutura continuam nas variáveis de ambiente, e a estrutura dos arquivos ERP, das planilhas e do SQL continua no código |
| D33 | **Carrosséis de indicadores na Produção, sobre o painel de TV** (`indicator_carousels`, `indicator_carousel_slides`, `CarouselBoard`, `static/js/tv.js`) | Os slides são os indicadores da Produção com outros filtros e períodos, então o serviço dono dos dados de OEE monta a página inteira; a TV reaproveita o carimbo, a troca das regiões `data-live`, o login e o modo quiosque do painel | Uma página com todos os slides, cada um com a sua região `data-live`, passados no navegador pelo tempo de cada slide; os números são trocados sem recarregar e sem sair do slide; o resumo do carrossel (`data-shape`) faz a TV recarregar quando a administração muda a estrutura; slides com a mesma consulta usam o mesmo resultado |
| D34 | **Um medidor de OEE total por processo** (`indicator_view.oee_dials`) | O OEE total só tem sentido dentro de um processo; juntar processos mistura metas e tempos de ciclo diferentes | Cada processo da seleção tem o seu Total (ponderado pela meta de peças) antes das próprias máquinas, na cor do processo; processo com uma máquina só não tem Total; máquinas sem processo dividem um Total comum |
| D35 | **Simulador de turnos calculado a cada abertura, sem gravar** (`domain/shift_simulation.py`, `services/shift_simulator.py`, rota `/indicators/shifts`; os turnos marcados ficam no endereço) | A simulação é uma pergunta do tipo "e se", não um dado da planta: sem tabela nem estado no servidor, quem tem acesso aos indicadores simula sem mudar nada, e o endereço pode ser compartilhado ou salvo como favorito | Cada abertura refaz a conta a partir dos apontamentos do período (até 12 meses), agrupados por processo, máquina e turno e guardados em cache até as tabelas de OEE mudarem |
| D36 | **Redistribuição proporcional à folga até o OEE limite** (o maior entre o parâmetro `shifts.reference_oee` e o OEE meta da máquina) | Distribui sem escolher um turno preferido e respeita o desempenho que cada máquina já alcança; um turno acima do limite não recebe peças; o usuário pode marcar quais turnos absorvem | É um modelo de capacidade: as peças são convertidas pelo tempo de ciclo de cada MAE e não vão para uma MAE que não faz a peça, mas pessoas, ferramentas e trocas de part number não entram; o déficit fica à vista para a decisão |
| D37 | **Demanda mensal copiada para a Produção** com a cópia das referências (`ref_demand`: mês, material e quantidade, a partir de `materials.demand_01..12` e do ano da demanda) | A Produção não lê tabelas do Planejamento (um dono por tabela), e o simulador precisa da demanda dos meses que já passaram | A cópia de um ano só é trocada por uma cópia nova do mesmo ano, então os meses do ano anterior continuam disponíveis quando o Planejamento passa para outro ano |
| D38 | **Tempo de ciclo por MAE numa tabela própria** (`material_cycle_times`: material, máquina e tempo; cópia `ref_cycle_times` na Produção) | A mesma peça roda em máquinas diferentes com tempos diferentes, e o tempo único do material errava a meta da folha de OEE, a carga da distribuição e o kanban; uma tabela à parte mantém o tempo geral do material para quem não tem tempo por MAE | Com tempo por MAE, a peça só vai para essas máquinas na distribuição e no simulador; a folha de OEE, os indicadores e o simulador usam o tempo da MAE da folha; o kanban usa o tempo da máquina do material; sem tempo por MAE, vale o tempo do material em qualquer máquina |

## 12. Privacidade: nenhum dado pessoal

O RELOWISA não guarda nem mostra dado pessoal. A regra vale para o banco, as telas, as exportações e os logs, e é conferida por teste.

| Ponto | Como é feito |
|---|---|
| Login (cabeçalho `X-MS-CLIENT-PRINCIPAL`) | A Identidade lê só as declarações de grupo (`claims.decode_principal`); nome, login e e-mail do token não são lidos. O principal leva grupos, papéis, permissões e departamentos |
| Permissões | Telas, filtros, plantas e departamentos são dados só a grupos; a simulação é de um grupo |
| Grupos do AD sem vínculo | `directory_codes_seen`: só o código e o último dia, até 40 códigos desconhecidos por login (`principal_service.codes_of`) |
| Áreas e folhas de OEE | A área agrupa máquinas e dá o Processo; a folha guarda a quantidade de pessoas por cargo e turno |
| Notas, caixas, Produzido, regras NPK, dispositivos, rampas, processos, importações | Só data e hora; quem pode alterar a tela altera ou apaga notas e desfaz recebimentos |
| Auditoria e log de execução | A auditoria guarda quando, método, caminho e resultado; o log não guarda usuário e `relowisa_shared.privacy.scrub` mascara endereços de e-mail em cada linha |
| Campos de usuário das tabelas ERP (`AENAM*`, `ERNAM`, `ANNAM`, `USNAM`, `UNAME`, `VERAN`) | Descartados na importação (`sap_tables.without_user_fields`) |

**Conferência na subida.** Cada serviço com banco termina o `schema.ensure` com `forget_people(conn)`: apaga qualquer tabela pessoal que encontrar, esvazia colunas pessoais e limpa campos de usuário guardados nos centros de trabalho. Os comandos são fixos (sem SQL montado com texto) e a rotina é idempotente (sem nada para apagar, não muda nada). O que estiver nos backups automáticos do servidor só some quando eles vencem.

**Testes.** `tests/integration/test_no_personal_data.py` usa a plataforma como duas pessoas (notas, Produzido, caixas criadas, recebidas e canceladas, folha de OEE, áreas, configurações, regras NPK, dispositivos, login com grupo desconhecido), confere que nenhuma tela mostra nome, login ou e-mail e procura os nomes, logins, e-mails e EDV em **todas as colunas de todas as tabelas**; depois monta um banco com tabelas e colunas pessoais preenchidas, sobe todos os serviços duas vezes e confere que tudo foi apagado e que o restante (auditoria, log, centros de trabalho) continua lá.

## 13. Departamentos

Os dados seguem Planta › Departamento › Família › Área › Máquina, e cada membro de um departamento vê e mantém só o que é do departamento. Nada disso é fixo no código: na primeira subida de um banco vazio, a Identidade cria um departamento padrão com as famílias iniciais, que podem ser renomeadas, desativadas ou apagadas na tela.

```mermaid
flowchart LR
  P[Planta] --> D[Departamento]
  D --> F[Família]
  D --> C[Controlador MRP]
  F --> A[Área]
  F --> L[Loop]
  A --> M[Máquina]
  L --> M
  F --> MAT[Material]
  C --> MAT
  C --> MD[Linha da ERP_MD04]
  MAT --> LQ[Linha da ERP_LQUA]
```

| Dado | Dono | Onde |
|---|---|---|
| Departamentos | identity | `departments` (`plant_id`, `code`, `name`, `active`, `is_default`) |
| Famílias | identity | `families` (`code`, `name`, `department_id`, `sort_order`, `active`) |
| Controladores MRP | identity | `mrp_controllers` (`code`, `department_id`) |
| Departamentos de um grupo | identity | `app_groups.departments` (vazio: nenhum; `*`: todos; ou os ids) e `app_groups.all_families` (gestor do departamento) |
| Departamento da máquina | planning | `machines.department_id` (vazio: herda da área, depois do loop) |
| Departamento da área | production | `areas.department_id` (vazio: herda da família) |

**Departamento de cada registro.** Material: o da família; sem família, o do controlador MRP; sem os dois, o padrão. Loop: o da família; senão, o dos controladores do loop. Máquina: o do cadastro; senão, o da área; senão, o do loop. Área: o do cadastro; senão, o da família. Linha da ERP_MD04: o do controlador. Linha da ERP_LQUA: o do material cadastrado; senão, o do controlador do material na ERP_MD04; senão, o padrão. A regra está em `Policy.department_of`, `controller_department` e `DepartmentView` (`material_department`, `loop_department`, `machine_department`, `area_department`), coberta por `tests/unit/shared/test_department_rules.py`.

**Do login ao filtro.**
1. A Identidade resolve os grupos do login e põe no principal os departamentos (`departments`, `all_departments`, `managed_departments`); o gateway guarda o principal por 15 s.
2. A política (`/internal/policy`) leva departamentos, famílias e controladores; os mapas (`/internal/families/*` do Planejamento e da Produção) dizem os loops, os controladores e o departamento de cada máquina, material e área.
3. `DepartmentView` junta os dois: `sees` e `can_edit` (por departamento), `can_edit_machine`, as listas de famílias, controladores, loops, máquinas e áreas visíveis e os filtros SQL por família e controlador, loop, máquina e área.
4. O gateway troca nos filtros da URL os valores de outro departamento (`narrow_query`, com os limites de campo de `Policy.field_rule`).
5. Os repositórios recebem os filtros pelo `Actor.scope_sql` (chaves `material`, `machine_id`, `loop_number` e `area_id`) ou pelos `*_sql` da view; as regras das páginas de detalhe (`security/access/checks.loop_visible` e `machine_visible`) recusam o endereço de outro departamento.
6. Para alterar, o serviço confere `can_edit` do departamento do registro; o gestor (`managed_departments`) também cria e renomeia as famílias do departamento.

**ERP_MD04 e ERP_LQUA por departamento** (`planning_service/services/department_imports.py`). Na ERP_MD04, um grupo de departamento apaga só as linhas dos controladores do departamento e grava só as linhas do arquivo desses controladores; as outras são contadas como ignoradas no registro da importação. Na ERP_LQUA, o mesmo pelo departamento de cada material (`MaterialDepartments`). Um grupo que gerencia só algumas famílias, sem ser gestor do departamento, troca só as linhas dos materiais das suas famílias e dos componentes deles na lista técnica, até 4 níveis (`services/leader_scope.py` e `domain/leader_rules.py`), e as outras famílias do departamento ficam como estavam (`ImportScope` junta as duas regras quando o grupo é gestor de um departamento e de famílias de outro). Para as cargas, `security/importer.importer` dá a um grupo sem famílias os seus departamentos como departamentos que ele mantém (`managed_departments`), então ele importa o departamento inteiro em todas as cargas (ERP_MD04, ERP_LQUA, PKHD e PKPS no Planejamento, atributos de materiais e tempos de ciclo, ERP_MSEG e metas por processo na Produção); um grupo sem departamento não troca nada, e o administrador ou um grupo com *Todos os departamentos* troca tudo.

**Escala.** Uma planta, um departamento, uma família ou um controlador novos são linhas novas nessas tabelas, sem nova publicação: as listas de famílias, departamentos e controladores das telas vêm delas. Os filtros de tela usam `IN (...)` com os ids e códigos do departamento de quem pergunta.

**Testes.** `tests/integration/test_departments.py` monta um segundo departamento (com famílias, controladores, loop, área, máquina, materiais, ERP_MD04 e ERP_LQUA), confere o cadastro, a visibilidade e a manutenção, a importação por departamento e o quadro de criptografia, e **abre todas as telas do menu** (mais as de caixas, recebimento e cadastro) como membro do segundo departamento procurando os códigos do primeiro.
