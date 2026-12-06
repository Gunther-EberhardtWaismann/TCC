# RELOWISA: qualidade, testes e análise estática

Documentos relacionados: [Requisitos](REQUISITOS.md) · [Arquitetura](ARQUITETURA.md) · [Deploy](DEPLOY.md) · [Banco MySQL](MYSQL.md)

## 1. Resumo

| Item | Meta | Resultado |
|---|---|---|
| Cobertura do backend (Python, linhas) | ≥ 75 % | **88,9 %** (20.955 linhas, 2.327 sem teste), medida no MySQL |
| Cobertura do frontend (JavaScript, linhas) | ≥ 25 % | **70,5 %** (2.417 de 3.429 linhas) |
| Testes | todos passando | backend: 70 arquivos, **403 testes** (242 unitários e 161 de integração), todos passando no MySQL; frontend: 10 arquivos, 90 testes |
| Regras do código: sem comentários, sem estado compartilhado entre requisições, uma responsabilidade por módulo, um dono por tabela | 0 violações | **0**, conferidas por testes (seção 2.6) |
| Ruff (0.17.3) | 0 | **0** |
| Bandit 1.9.4 (segurança Python) | 0 de severidade alta | **0 alta**; 111 média e 4 baixa, triadas na seção 5 |
| Versões do Python | 3.12 (imagens) a 3.14 (Web App) | suíte inteira passando no 3.13 (com cobertura) e no 3.14 com as versões mais novas das bibliotecas |

## 2. Estratégia de testes

Os testes ficam em três camadas: regras puras sem banco (unitários), telas e fluxos pelo gateway real com o MySQL (integração) e scripts do navegador (frontend). Cada arquivo de teste roda no próprio processo e no próprio banco.

### 2.1 Rotas e telas

- **Todas as rotas** (`tests/integration/test_route_coverage.py`): `tests/data/original_routes.txt` guarda as 166 declarações de rota da plataforma (`@get`, `@post` e `@route`). Para cada método e caminho, o teste monta um exemplo e confere que existe um serviço que o atende e que é esse o serviço que o gateway escolhe. Os arquivos estáticos e o ícone ficam com o gateway.
- **Varreduras de telas**: `test_planning_pages.py` abre todas as telas do Planejamento com o banco vazio e com dados, e cada página do indicador de necessidades; `test_identity_admin.py` abre as páginas da administração; `test_production.py`, `test_activity_audit.py` e `test_portal_assistant.py` fazem o mesmo nos outros serviços. Qualquer erro ou desvio para a página de erro derruba o teste.
- **Fluxos**: `test_planning_flows.py` (dados mestres criados, alterados e apagados; calendário de produção e cálculo; modelos de importação; prévia e gravação da importação de materiais; BoM montada das tabelas ERP; exportações; quadro do sequenciamento e programação; dispositivos, tamanhos e regras de NPK; sincronização da demanda; famílias do indicador), `test_planning_services.py` (excedente da programação, posição do estoque, distribuição limitada pelos dispositivos e pela capacidade), `test_production.py` (folha de OEE calculada, salva, exportada e apagada; áreas; metas salvas e importadas; modelos de importação de ida e volta; envio inválido recusado) e `test_needs_report.py` (mínimo e máximo do cálculo de kanban, estimativa dos materiais sem cartões, filtros que não mudam os limites).

### 2.2 Regras de negócio (unitários)

As regras puras ficam em `domain/` de cada serviço, sem banco e sem HTTP, e são testadas diretamente:

- `tests/unit/planning` (15 arquivos): matemática e classes do kanban, capacidade, backlog da demanda, série dos componentes, regras de NPK, códigos dos cartões, rampa do sequenciamento, tabelas ERP e calendário das necessidades, limites do indicador de necessidades, saldo pela BoM descendente, caixas virtuais e notas, liberação por controlador MRP, regra do material acabado (ordem das listas, prefixos, expressões com `*` e `?`, palavras de material em processo, valores recusados e limites) e código de barras Code 128.
- `tests/unit/production` (9 arquivos): folha de OEE (inclusive a hora só com perdas, o tempo de ciclo ponderado e os part numbers por hora vindos dos parâmetros, sem perder o que já foi preenchido), simulador de turnos (meses padrão, agrupamento por processo, máquina e turno, OEE limite, capacidade e folga, distribuição proporcional à folga nos dois modos, folga usada uma vez só, situação de cada turno, demanda por processo e por dia, números, textos e links da tela), estatísticas de OEE, medidas dos indicadores (inclusive as séries e metas por processo, o OEE de cada dia e as perdas por máquina), nomes das metas, regras dos slides dos carrosséis (`test_carousel_slides.py`: nome e tempo, indicadores, períodos, filtros, tempo de cada slide, formato e ordem), medidores e gráficos dos indicadores e dos carrosséis (`test_indicator_view.py`: um medidor Total por processo, tempos da TV e limite de processos dos parâmetros) e limites do arquivo do histórico de OEE (`test_history_limits.py`).
- `tests/unit/shared`: tradução do SQL para o MySQL, datas e fusos das plantas, gráficos e medidores (inclusive o gráfico por processo e a faixa do dia de hoje), assinatura entre os serviços, regras de departamento (`test_department_rules.py`, 9 testes), segurança do transporte (`test_transport_security.py`, 4 testes) e parâmetros do sistema (`test_parameters.py`, 7 testes: cada padrão volta igual pela tela, todo texto das telas traduzido, números, listas e pares lidos e recusados com o motivo, valor guardado inválido ignorado, leitura pela política e regras entre campos).
- `tests/unit/test_group_codes.py`: reconhecimento do Object ID dos grupos do AD e o quadro **Grupos do AD sem vínculo**.
- `tests/unit/test_documentation_index.py`: a busca do Rex nos manuais (palavras sem acento, trechos das seções, resposta nos quatro idiomas, pasta da documentação achada a partir do serviço).

Os testes unitários rodam sem MySQL (`python -m pytest tests/unit`).

### 2.3 Funções da plataforma (integração)

| Área | Arquivos | O que conferem |
|---|---|---|
| Caixas virtuais e recebimento | `test_virtual_boxes.py`, `test_mixed_boxes.py` | Caixas com as peças produzidas e as cobertas pelo excedente; vários materiais na mesma caixa; caixa cancelada libera as peças e o número não volta; recebimento confirmado, desfeito e com observação; etiqueta com o número e o Code 128; notas das caixas lidas das linhas da Programação |
| Programação | `test_schedule_notes.py`, `test_schedule_tab_access.py`, `test_schedule_switches.py`, `test_machine_size_redistribution.py`, `test_sequencing_board.py` | Notas por linha; acesso por aba; liberação das caixas e da coluna Tipo por controlador MRP; redistribuição ao salvar os tamanhos; rampa com material dividido entre máquinas |
| Cálculos | `test_calculation_bom.py` | A linha do acabado mostra a BoM descendente com o tratado e o pré-usinado que entram no saldo |
| Material acabado | `test_finished_materials.py` | Regra padrão em uso até a primeira gravação; a verificação explica por que um material é ou não acabado; a regra salva muda os materiais dos Cálculos e lista os que deixaram de ser acabados; valores errados são recusados sem mudar a regra salva; expressões e lista de sempre acabados |
| Indicadores por processo e painel de TV | `test_tv_panel.py` | Dois processos da mesma linha com barras, linhas de meta e medidores próprios, sem somar peças nem metas; um processo mantém o gráfico por turno e o botão do painel leva o filtro; o painel guarda o filtro e as regiões ao vivo, e o carimbo muda quando uma folha de OEE é salva; painel da montagem sem dados |
| Carrosséis de indicadores | `test_carousels.py` | O administrador monta um carrossel com os 10 indicadores, muda, ordena e remove slides e recebe os erros de nome e de tempo; a TV mostra os slides com o próprio tempo, filtro e números, um Total por processo e o aviso do slide sem dados; o carimbo responde sem cache e muda com a folha de OEE e com o slide, e o formato muda com a estrutura; só os carrosséis ligados aparecem e abrem; o tempo padrão dos slides vem dos parâmetros do sistema |
| Simulador de turnos | `test_shift_simulator.py` | Um processo com duas máquinas mostra meta, demanda do ERP por dia e peças boas; retirar o 3º turno da MACHINE-02 leva as peças para a MACHINE-01 e deixa o 1º turno da MACHINE-02 como *Mesma máquina*; todos os turnos do processo absorvem quando escolhido, com o OEE limite digitado; valores errados no endereço voltam ao padrão; a demanda de um ano continua na cópia quando o Planejamento passa para outro ano |
| Parâmetros do sistema | `test_system_parameters.py` | As 10 seções e as páginas de cada uma; um valor errado não salva nada e diz o que corrigir, também nas regras entre campos; o valor salvo chega à tela de outro serviço e volta ao padrão com *Restaurar os valores padrão*; listas com um valor por linha mantêm as regras de ordem |
| Grupos do AD | `test_group_codes.py` | Grupo sem Object ID não dá acesso e aparece no quadro; *Vincular ao grupo* libera o acesso; vínculos inválidos recusados |
| Departamentos | `test_departments.py` (9 testes) | Administrador monta departamento, famílias e controladores; cada grupo vê só o próprio departamento em todas as telas; ERP_MD04, ERP_LQUA e PKHD importadas trocam só as linhas do departamento ou da família do grupo; quadro Criptografia na página do banco |
| Sem dados pessoais | `test_no_personal_data.py` | Depois do uso normal, nenhuma tabela nem tela tem nome, login, e-mail ou EDV; e-mail no terminal vira `[e-mail]`; a limpeza na subida apaga qualquer dado pessoal encontrado no banco e pode rodar várias vezes |

### 2.4 Acesso pelo gateway

- **Harness `tests/support/stack.py`**: sobe os serviços e o gateway num processo só, ligados por WSGI pelo mesmo `ServiceRegistry` da produção. Cada pedido do teste passa pelo gateway real: principal resolvido pela Identidade, assinatura, guarda do serviço e resposta. Só a rede fica de fora.
- **Acesso** (`test_access.py`): no modo `azure`, com o cabeçalho do login do Entra ID, quem não entrou recebe 401 e quem não está num grupo da plataforma recebe 403; cada grupo lê as telas; administração, console SQL e cargas só para quem pode; o gestor de uma família só altera a própria família (materiais, máquinas, quadro, áreas, folhas e metas); o menu esconde o que o grupo não abre; carrosséis e parâmetros do sistema só para administradores, e a lista dos carrosséis para todos.
- **API interna**: `test_planning_internal.py` (referências com a versão do conteúdo, mapas das famílias, códigos e opções, vínculos de planta, tipo desconhecido recusado) e o principal da Identidade em `test_identity_admin.py`.

### 2.5 Segurança entre os serviços

| Teste | O que confere |
|---|---|
| `tests/unit/shared/test_signing.py` | A assinatura vale só para o próprio método, caminho com a consulta, principal e serviço que chama; dura 5 min; não vale com outro segredo, sem cabeçalho ou com horário inválido; o conteúdo assinado aceita texto com acento; cada serviço exige `RELOWISA_INTERNAL_SECRET` |
| `tests/unit/test_gateway_headers.py` | O gateway apaga `X-Relowisa-*`, `X-MS-CLIENT-PRINCIPAL*` e `X-MS-TOKEN-*` vindos do navegador, mantém idioma e cookies, monta os `X-Forwarded-*` e passa um envio grande para um arquivo temporário |
| `tests/integration/test_gateway_security.py` | `/internal/*` responde 404 no gateway (inclusive `POST /internal/query`); um serviço recusa com 401 a chamada interna sem assinatura, com assinatura vencida ou de outro caminho; cabeçalhos assinados forjados no navegador não escolhem o principal; o cabeçalho do login só vale com a autenticação do cloud provider ligada (`WEBSITE_AUTH_ENABLED` ou `RELOWISA_TRUST_HEADER`); com a Produção fora do ar só as telas dela respondem 503; sem a Identidade ninguém entra; tudo volta ao normal quando o serviço volta |
| `tests/unit/shared/test_transport_security.py` | Com TLS pedido, uma conexão sem TLS é fechada (`Ssl_version` vazio) e uma com TLS segue com a verificação do certificado e do nome; só um servidor local fica sem TLS; no cloud provider um pedido em HTTP recebe 301 para o HTTPS e o `/health` não |

Para saber se esses testes pegam um defeito de verdade, cinco defeitos foram colocados de propósito no código, um de cada vez: o gateway repassar o `X-MS-CLIENT-PRINCIPAL`; a guarda aceitar chamada interna sem assinatura; o gateway repassar `/internal/*`; a assinatura valer 10 min; o cabeçalho do login valer sem a autenticação do cloud provider. Cada defeito deixa um teste vermelho. O teste do `/internal/*` usa rotas internas reais do Planejamento (`/internal/reference/data`, `/internal/machine-codes`, `/internal/database` e `POST /internal/query`), porque o Planejamento recebe os caminhos sem dono.

### 2.6 Regras do código conferidas por testes

| Teste | Regra |
|---|---|
| `tests/unit/test_code_rules.py` | Lê os tokens e a árvore sintática de cada arquivo Python de `shared`, `services`, `tools` e `tests`, e os templates, o JavaScript e o CSS: nenhum comentário nem docstring; nenhum atributo de função usado como estado (também em atribuição múltipla, `for` e `with`), `global` ou `setattr` dentro de função; nenhum dicionário, lista ou conjunto no nível do módulo ou da classe; nenhuma janela do navegador (`alert`, `confirm`, `prompt`) no JavaScript e nos templates. Um teste confere o próprio verificador com uma amostra de nove problemas |
| `tests/unit/test_table_ownership.py` | Cada tabela é criada por um serviço só; nenhum serviço faz SQL nas tabelas de outro; a biblioteca comum não faz SQL nas tabelas dos serviços; um teste confere o próprio verificador |

Os testes de integração usam um banco só para todos os serviços (modo compartilhado), então não pegariam um serviço lendo a tabela de outro. Por isso a regra de um dono por tabela tem o teste próprio `test_table_ownership.py`, que lê o SQL do código.

### 2.7 Processo único, ferramentas e frontend

- `tests/integration/test_database_split.py`: confere o plano sem mudança, a divisão com o filtro de `app_settings` e `import_log`, a recusa de bancos existentes sem `--replace`, o modo compartilhado que pode rodar duas vezes e a origem inexistente ([banco MySQL](MYSQL.md), seção 4).
- `tests/integration/test_dev_server.py`: os sete serviços num processo (`/health`, sete telas, `/internal/*` fechado) e as pastas que o servidor de desenvolvimento põe no caminho de importação.
- `tests/integration/test_web_app_entry.py`: carrega o `wsgi.py` da raiz como o gunicorn do Web App: os serviços registrados dentro do processo atrás do gateway, a saída do processo indo para o terminal da administração, sete telas abrindo e `/internal/*` fechado; e o `gunicorn.conf.py` com a porta de `PORT`, 1 processo, 8 threads, prazo de 600 s e cabeçalhos de 64 KB.
- `tests/unit/test_local_apps.py`: num processo só, cada serviço é registrado antes de ser criado, então uma chamada feita durante a subida (o pré-carregamento do Planejamento pede dados à Produção, que confere as referências no Planejamento) espera o serviço dentro do processo em vez de sair pela rede.
- `tests/js/*.test.js` (10 arquivos, 90 testes, node:test e jsdom): os scripts de `shared/relowisa_shared/web/static/js`: tabelas e ordenação, datas, metas, carregamento parcial, janelas e menus do site, sugestões, abas na barra do topo, dicas dos gráficos, folha de OEE com cálculo ao digitar e cores pelos limites dos parâmetros, programação e componentes, notas, caixas virtuais (com vários materiais), recebimento, filtro da linha do tempo e painel de TV (carimbo igual mantém a página, carimbo novo troca só as regiões ao vivo e mantém o filtro, sem rede os números ficam e as consultas se espaçam, sessão vencida recarrega a página uma vez, filtros, tema e ponteiro escondido) e carrossel (cada slide pelo próprio tempo, com a barra; botões, pontos e setas; pausa; troca no lugar com os tempos novos dos parâmetros; recarga quando o carrossel muda; na administração, só os campos de cada indicador).

### 2.8 Conferências fora da suíte

Feitas com o pacote no gunicorn, a mesma linha de comando do Web App e o login do cloud provider simulado pelo cabeçalho do App Service:

- **Rotas por HTTP**: todas as rotas GET pedidas com o login de um administrador, de um operador e sem login.
- **Criação simultânea de caixas**: 12 rodadas de dois pedidos ao mesmo tempo disputando as mesmas peças; em todas, exatamente um pedido é aceito e nenhum número de série se repete, porque a reserva do número trava a linha do contador dentro da transação e a coluna tem índice único.
- **Código de barras**: as barras da etiqueta aberta no navegador lidas pixel a pixel e decodificadas no número de série com o símbolo de conferência válido; a tabela dos 106 símbolos comparada com a de uma biblioteca de código de barras.
- **TLS de ponta a ponta**: um MySQL 8 com certificado de uma autoridade própria e `require_secure_transport = ON`. Com `MYSQL_SSL=1` e `MYSQL_SSL_CA` apontando para essa autoridade, a conexão usa TLSv1.3 (`TLS_AES_256_GCM_SHA384`) e o quadro Criptografia mostra "certificado do servidor conferido"; com outra autoridade a conexão é recusada; um cliente sem TLS é recusado pelo servidor.
- **Telas no navegador**: as telas abertas no Chromium em português, em tela larga, no celular (sem rolagem lateral da página) e no tema escuro, sem erro de JavaScript e sem nome, login ou e-mail na página. As telas de Materiais, Máquinas, Áreas, Loops, Distribuição, Necessidades, Estoque, Programação e Configurações de OEE abertas como membro de um departamento mostram só os códigos dele.
- **Painel de TV ao vivo**: o painel aberto no Chromium (1920 × 1080, tema escuro) com um filtro de processo e, ao lado, um salvamento da folha de OEE feito pela mesma rota do operador (`POST /oee/<máquina>/<dia>/autosave`): o número novo apareceu em cerca de 11 s, sem recarregar a página (um marcador gravado na página continuou lá e a página foi carregada uma vez só), com o mesmo filtro, o carimbo novo e a hora nova em *Atualizado às*. O carimbo responde com `Cache-Control: no-store` e, sem login, com 401; o painel cabe em 1920 × 1080 sem rolagem.
- **Carrosséis no navegador**: um carrossel com os 10 indicadores aberto no Chromium (1920 × 1080, tema escuro), passando slide a slide pelo botão Próximo: cada slide coube na tela sem rolagem e sem erro de JavaScript. As telas de administração dos carrosséis e dos parâmetros e a dica do turno com o share da meta do dia foram conferidas no tema claro.

## 3. Como rodar

```bash
pip install -r requirements-dev.txt
export MYSQL_HOST=127.0.0.1 MYSQL_USER=relo MYSQL_PASSWORD=relo MYSQL_SSL=0   # o servidor MySQL dos testes
python tests/run_tests.py                     # todos os testes do backend + cobertura (falha abaixo de 75 %)
python tests/run_tests.py gateway signing     # só os arquivos com "gateway" ou "signing" no caminho
python tests/run_tests.py --no-cov            # mais rápido, sem cobertura
python -m pytest tests/unit                   # só os unitários, sem MySQL

npm ci
npm test                                      # testes do frontend (node:test + jsdom)
npm run coverage                              # cobertura do frontend (c8, falha abaixo de 25 %)
```

- Cada arquivo de teste roda **no seu próprio processo e no seu próprio banco** `relowisa_t_<execução>_<número>`, apagado no fim; cada execução tem o próprio prefixo, então duas execuções no mesmo servidor não apagam o banco uma da outra. O usuário do MySQL precisa de CREATE e DROP nesses bancos.
- Nos testes de integração todos os serviços usam esse banco (modo compartilhado). O pré-carregamento do Planejamento fica desligado (`RELOWISA_WARMUP=0`) e a cópia das referências da Produção é conferida a cada requisição (`RELOWISA_REFERENCE_TTL=0`).
- O `run_tests.py` junta a cobertura de todos os processos e grava `coverage/coverage.xml` (lido pelo SonarCloud) e o total no terminal. O frontend grava `coverage/js/lcov.info`.

## 4. Cobertura por serviço

| Pacote | Linhas | Sem teste | Cobertura |
|---|---|---|---|
| `services/gateway` | 265 | 25 | 90,6 % |
| `services/identity` | 1.308 | 235 | 82,0 % |
| `services/planning` | 9.511 | 1.177 | 87,6 % |
| `services/production` | 3.919 | 278 | 92,9 % |
| `services/activity` | 277 | 17 | 93,9 % |
| `services/assistant` | 262 | 20 | 92,4 % |
| `services/portal` | 144 | 10 | 93,1 % |
| `shared/relowisa_shared` | 4.912 | 544 | 88,9 % |
| `tools/database_split` | 283 | 6 | 97,9 % |
| `tools/dev_server`, `tools/web_app` e `tools/paths.py` | 74 | 15 | 79,7 % |
| **Total** | **20.955** | **2.327** | **88,9 %** |

Os `wsgi.py` (dos serviços e o da raiz) e os `__main__.py` das ferramentas só montam o processo e ficam fora da medição; o `tools/web_app`, que o `wsgi.py` da raiz chama, é medido. Os menores números são o da Identidade, cujas telas de administração têm muitos ramos de formulário, e o da parte do servidor de desenvolvimento que abre a porta de rede.

## 5. Análise estática e de segurança

| Ferramenta | Configuração | Onde roda |
|---|---|---|
| **Ruff** | `pyproject.toml`: `E`, `W`, `F`, `I` (imports organizados), `B006` e `B008` (valores padrão mutáveis ou calculados), `S105` e `S106` (senhas fixas), `S307` (`eval`), `S506` (`yaml.load`), `ERA` (código comentado) | CI e local (`ruff check .`) |
| **Bandit** | `pyproject.toml` (`[tool.bandit]`, sem `tests`) | CI: falha com severidade alta (`-lll -iii`), relatório completo como artefato |
| **SonarCloud** | `sonar-project.properties` (`shared`, `services` e `tools`; testes em `tests`; os dois relatórios de cobertura; `wsgi.py`, `__main__.py` e templates fora da cobertura; catálogo de traduções fora da duplicação) | CI, quando existem o segredo `SONAR_TOKEN` e a variável `SONAR_ORGANIZATION` |

Triagem do Bandit:

| Regra | Qtde | Triagem |
|---|---|---|
| B608 (SQL montado com texto) | 106 | Os nomes de tabela e coluna vêm de constantes do código ou de listas fechadas (colunas que existem nos dois lados em `tools.database_split`, tabelas do próprio serviço na visão do banco, listas fixas de colunas das caixas e das notas, expressões de coluna dos filtros por departamento); **os valores sempre vão como parâmetros**, com um marcador `?` por valor e limites convertidos para número inteiro. O console SQL (`/query`) é só do superadministrador, aceita um único `SELECT` e roda numa transação somente leitura (`START TRANSACTION READ ONLY`) |
| B610 | 4 | Falso positivo: `extra()` em `planning_service/domain/distribution.py` (3) é uma função do próprio cálculo e, em `planning_service/api/sap_routes.py` (1), um parâmetro que devolve o filtro do departamento; nenhum é o `QuerySet.extra` do Django |
| B104 (escuta em todas as interfaces) | 1 | `shared/relowisa_shared/service/settings.py`: padrão do contêiner, atrás da entrada do container hosting platform; o servidor de desenvolvimento escuta em `127.0.0.1` |
| B110 (`except: pass`) | 4 | Pontos em que uma falha não pode derrubar a requisição: ajuste opcional da sessão do MySQL nos carimbos de mudança (`change_tracking.py`), escrita na saída original durante a captura do log (`events/capture.py`, 2) e fuso de planta com nome inválido (`session_zone.py`, que segue com `MYSQL_TIMEZONE` ou o fuso do servidor) |

## 6. Integração contínua

`.github/workflows/ci.yml`, a cada push e pull request:

1. **backend**: Python 3.12 e MySQL 8.4 num contêiner de serviço, `python tests/run_tests.py --fail-under 75` (todos os testes do backend no MySQL, com cobertura).
2. **frontend**: Node 22, `npm ci`, `npm run coverage` (falha abaixo de 25 %).
3. **static-analysis**: `ruff check .` e Bandit (falha em severidade alta).
4. **compose**: `docker compose up --build --wait` com os sete serviços e o MySQL (cada serviço com dados no próprio banco) e 16 caminhos pedidos pelo gateway (`/health` e as telas principais de cada serviço).
5. **sonarcloud**: com os dois relatórios de cobertura; precisa do segredo `SONAR_TOKEN` e da variável `SONAR_ORGANIZATION`.
