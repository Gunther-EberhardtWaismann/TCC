# RELOWISA — Documentação (Português)

🌐 **Idiomas:** [English](DOCUMENTATION.en.md) · [Português](DOCUMENTACAO.pt.md) · [Español](DOCUMENTACION.es.md) · [Deutsch](DOKUMENTATION.de.md)

## 1. Visão geral

O RELOWISA é a plataforma web de **gestão de kanban** da Flowboard. Ele dimensiona os loops de kanban, ordena os cartões pela necessidade de entrega, distribui os materiais pelas máquinas, programa o chão de fábrica, controla as caixas produzidas, acompanha a OEE e os indicadores de produção e os mostra nas TVs da fábrica (Painel de TV e carrosséis). A lista de materiais (BoM) é montada a partir das tabelas ERP importadas.

- **Tecnologia:** Python com Bottle, sete microsserviços atrás de um gateway (seção 27) e managed relational database (seção 28).
- **Organização:** Planta › Departamento › Família › Área › Máquina, tudo cadastrado na tela (seção 2).
- **Acesso:** só pelos grupos de segurança do Example Identity Provider; a plataforma não guarda nenhum dado pessoal (seções 3 e 24).
- **Idiomas:** português, inglês, espanhol e alemão. Código, tabelas, colunas e URLs estão em inglês.
- **Parâmetros do sistema:** limites, prazos, listas e palavras de negócio são ajustados na tela, sem mudar o código (seção 22).

Grupos do menu lateral:

| Grupo | Telas |
|---|---|
| Dados mestres | Departamentos, Materiais, Máquinas, Tamanhos por máquina, NPK e lot size, Dispositivos, Loops, Parâmetros |
| Chão de fábrica | Folhas de OEE, Metas de peças, Áreas, Configurações de OEE |
| Indicadores | Produção, Setup, Mensal, Necessidades, Apontamentos |
| Planejamento | Cálculos, Sequenciamento, Distribuição nas máquinas, Linha do tempo, Programação, Lista de materiais, Centros de trabalho |
| Dados ERP | Estoque do depósito, Necessidades, Calendário de necessidades, Kanbans no ERP |
| Ferramentas | Importações, Consulta SQL, Auditoria e retenção, Banco de dados, Sobre |
| Administração | Só para superadministradores (seção 22) |

## 2. Organização: planta, departamento, família, área e máquina

Cada nível é um cadastro feito na tela, sem nada fixo no código. Uma nova planta, um novo departamento ou uma nova família entram só com cadastro.

| Nível | Onde se cadastra |
|---|---|
| Planta | *Administração › Plantas* (código, nome, ativa, fuso horário e planta padrão) |
| Departamento | *Administração › Departamentos e famílias*; pertence a uma planta |
| Família | *Administração › Departamentos e famílias* ou a tela **Departamentos**; pertence a um departamento |
| Controlador MRP | *Administração › Departamentos e famílias*; pertence a um departamento |
| Área | **Áreas**; recebe um departamento ou herda o da família |
| Máquina | **Máquinas**; recebe um departamento ou herda o da área ou do loop |

**Departamento de cada registro:**

- Material: o da família; sem família, o do controlador MRP; sem os dois, o departamento padrão.
- Loop: o da família; senão, o dos controladores MRP do loop.
- Máquina: o departamento escolhido no cadastro; vazio, o da área; senão, o do loop.
- Área: o departamento escolhido no cadastro; senão, o da família.
- Linha da ERP_MD04: o do controlador MRP. Linha da ERP_LQUA: o do material cadastrado; senão, o do controlador MRP do material na ERP_MD04.
- Controladores MRP sem departamento e registros sem vínculo ficam no departamento padrão, que o administrador escolhe.

**Departamentos e famílias** (`/admin/departments`):

- Departamentos: criar, renomear, mudar de planta, desativar, marcar como padrão e apagar. O código tem de 1 a 20 letras, números, `-` ou `_`. Só se apaga um departamento sem famílias, fora de todos os grupos e que não seja o padrão.
- Famílias: criar pelo nome (o código sai do nome; nomes repetidos são recusados), mudar de departamento, ordenar, desativar e apagar. Só se apaga a família que nenhum material, loop, área ou grupo usa; nos outros casos, desative.
- Controladores MRP: ligar a um departamento (vários de uma vez, separados por espaço, vírgula ou ponto e vírgula), mover e liberar. A tela lista os controladores em uso na ERP_MD04 e nos materiais que ainda estão sem departamento.

**Tela Departamentos** (`/departments`, em Dados mestres): árvore Planta › Departamento › Família com os loops, áreas, máquinas e controladores MRP de cada departamento e as contagens de famílias, áreas, máquinas e materiais. Cada pessoa vê só os departamentos dos seus grupos. O gestor do departamento cria, renomeia e desativa as famílias do departamento ali; apagar família fica com os administradores.

**O que cada departamento vê e mantém:** quem está num grupo de um departamento vê só o que é desse departamento em todas as telas, indicadores e listas de filtro. Só os membros do departamento alteram materiais, tempos de ciclo, máquinas, loops, metas, notas e marcas da Programação dele. Abrir pelo endereço uma página de outro departamento (detalhe de material, máquinas e materiais de um loop, setup por tamanho, calendário de produção, folha de OEE, etiqueta de caixa) é recusado. Administradores e grupos com *Todos os departamentos* veem tudo. A lista de materiais e os centros de trabalho são dados mestres comuns do ERP, só de leitura para quem tem acesso à tela.

**Planta da barra superior:** quem vê mais de uma planta tem um seletor ao lado do idioma. As listas mostram a planta escolhida, e os registros novos são criados nela (ou na única planta da pessoa, ou na planta padrão).

## 3. Acesso e grupos do directory service

A plataforma não tem tela de login própria. A autenticação integrada do cloud provider (App Service ou Container Apps) faz o login com a conta Microsoft, e a plataforma lê só os **grupos de segurança** do token do Example Identity Provider. Nada da pessoa é guardado.

**Grupos internos** (reconhecidos pelos Object IDs da configuração `RELOWISA_GROUP_IDS`):

| Grupo | O que pode alterar |
|---|---|
| `DEMO_PLATFORM_ADMIN` | Tudo: importações, banco de dados, consulta SQL, configurações, regras de cálculo, todos os departamentos e famílias |
| `DEMO_FAMILY_ALPHA`, `_DISCS`, `_HOUSING`, `_PLATES`, `_SHAFTS` | Tudo da própria família: materiais, tempos de ciclo, máquinas, loops, parâmetros, calendários, cálculos, rampas, metas, folhas de OEE e as importações da família. As outras famílias ficam só para leitura |
| `DEMO_OPERATORS` | Preencher as folhas de OEE; o resto é só leitura |

- Quem não está em nenhum grupo vê a página "Sem acesso".
- Quem está em vários grupos recebe a soma deles.
- O que a pessoa não pode alterar aparece esmaecido, e o servidor recusa de qualquer forma. Uma alteração que nenhuma regra cita é só do administrador.
- Depois de mudar de grupo no Entra ID, a pessoa sai em `/.auth/logout` e entra de novo.

**Grupos criados na plataforma** (*Administração › Grupos*): o token traz o **Object ID** de cada grupo do AD, então um grupo novo só é reconhecido com o Object ID preenchido.

1. Crie o grupo de segurança no Example Identity Provider, coloque as pessoas nele e adicione-o em *Enterprise applications › (aplicativo do RELOWISA) › Users and groups*.
2. Copie o Object ID em *Example Identity Provider › Groups › (grupo) › Overview*.
3. Em *Administração › Grupos*, crie o grupo e cole o código em **Object ID do grupo no directory service**.

O quadro **Grupos do AD sem vínculo** lista os códigos de grupos do AD que chegaram no login e não pertencem a nenhum grupo, só com o código e o último dia. **Vincular ao grupo** liga o código a um grupo em um clique, e o acesso vale em até 15 segundos.

**Poderes de um grupo:** superadministrador; departamentos (um ou mais, ou *Todos os departamentos*); famílias que gerencia; *Gerencia todas as famílias dos seus departamentos* (gestor do departamento); preencher folhas de OEE; plantas; acesso às telas; filtros por campo; permissões de importação. Um grupo sem departamento aparece como *Sem departamento* e os membros dele não veem dados de departamentos.

**Configuração no cloud provider** (uma vez): *Authentication* › provedor Microsoft com **Require authentication**; no registro do aplicativo, *Token configuration* › **Add groups claim** › *Groups assigned to the application*; em *Enterprise applications › Users and groups*, adicione os grupos; no aplicativo, a variável `RELOWISA_GROUP_IDS` com os pares `NOME=object id` separados por `;`. O caminho `/health` fica fora da autenticação. Passo a passo em `docs/tecnica/DEPLOY.md`.

**Modos de autenticação** (`RELOWISA_AUTH`): `azure` (padrão no cloud provider: exige a autenticação integrada e o cabeçalho de login), `dev` (grupos de `RELOWISA_DEV_GROUPS`, para testes) e `off` (sem login, todos são administradores; padrão fora do cloud provider, só para desenvolvimento).

## 4. Interface

- **Visual neutro:** faixa de destaque em cor única no topo, menu lateral escuro (grupos que abrem e fecham, modo só ícones), barra superior branca com o título, o seletor de idioma, os botões de tema, os papéis vindos dos grupos e o logotipo da Flowboard (`shared/relowisa_shared/web/static/img/notify-192.png`). Cartões e botões com cantos arredondados, mensagens numa barra escura na parte de baixo.
- **Temas:** claro, escuro e alto contraste. A escolha fica no navegador; na primeira visita segue o sistema operacional.
- **Fonte:** "Noto Sans" quando instalada; senão Noto Sans (SIL Open Font License, em `static/fonts`). Nada é carregado da internet.
- **Rodapé:** o texto e os links legais vêm de *Administração › Configurações* ou de `FOOTER_TEXT` e `FOOTER_LINKS` em `shared/relowisa_shared/platform.py`.
- **Idioma:** Português (Brasil), Español (España), English (United Kingdom) e Deutsch (Deutschland), no cookie `relowisa-lang`; sem ele vale o idioma do navegador. Valores ERP e dados próprios (descrições) não são traduzidos.
- **Data e hora:** cada planta tem o seu fuso horário (padrão America/Sao_Paulo) e tudo é registrado no horário local da planta da requisição. O formato de data é um só para o sistema inteiro (padrão DD.MM.AAAA), escolhido em *Administração › Configurações › Data e hora*. Os campos de data usam o calendário próprio da plataforma (setas, Page Up e Page Down, Home, End, Enter, Esc, Alt+↓; aceita 19.11.2026, 19/11/26 ou 01122026). Endereços e formulários usam AAAA-MM-DD.
- **Filtros:** listas no estilo do filtro de coluna do Excel, com pesquisa, *Selecionar tudo*, *Limpar* e **OK**. Nos indicadores, os filtros atualizam só o conteúdo, sem recarregar a página, e o endereço acompanha a seleção.
- **Gráficos:** dicas com os valores ao passar o mouse; clicar num elemento filtra a página (Ctrl/Shift soma itens). Tabelas com cabeçalho ordenável por clique, Enter ou espaço.
- **Diálogos e listas:** confirmações e avisos usam a janela do site, com botões que dizem a ação; nas ações sem volta o botão fica vermelho e o foco começa em desistir. Toda lista de escolha e todo campo com sugestões usa o menu do site.
- **Abas e botão Voltar:** Ctrl+clique, botão do meio ou *Abrir em nova aba* abre uma aba da plataforma (`/tabs`; **+** ou Ctrl+T abre, × ou Ctrl+W fecha). Toda tela, menos o Início, tem o botão **Voltar**.
- **Arquivos estáticos:** o endereço de cada script e estilo leva um carimbo do conteúdo (`?v=…`), então o navegador nunca mistura arquivos de publicações diferentes.

## 5. Fluxo de trabalho típico

1. Cadastre plantas, departamentos, famílias e controladores MRP (seção 2) e ligue os grupos do AD (seção 3).
2. Em **Importações**, carregue as tabelas ERP da lista de materiais, a MAKT, a T001L, a PVBE, a PKHD, a ERP_MD04 e a ERP_LQUA (seção 6). A BoM, os tamanhos nominais e a demanda são recalculados sozinhos.
3. Cadastre **máquinas**, **loops**, **áreas**, **tamanhos por máquina**, **dispositivos** e as **regras de NPK e lot size**; importe os tempos de ciclo.
4. Defina os **parâmetros** de capacidade e o **calendário de produção** de cada máquina.
5. Confira a **Distribuição nas máquinas**, rode os **Cálculos** e arrume os cartões no **Sequenciamento**.
6. No chão de fábrica, use a **Programação**, as **caixas virtuais**, o **recebimento** e as **folhas de OEE**.
7. Acompanhe os **Indicadores**.

## 6. Importações

**Importações** (`/imports`) é a única página de carga de arquivos: um cartão por arquivo, um arquivo por carga. Cada cartão mostra o que a carga faz, a última carga com sucesso (data, arquivo, linhas), o último erro e o botão de envio, e tem **Baixar modelo** (um .xlsx com os cabeçalhos, uma linha de exemplo e a aba *Instructions*). O histórico lista todas as cargas. Cada pessoa vê só os cartões que pode carregar.

| Cartão | Conteúdo |
|---|---|
| Necessidades (ERP_MD04) | Exportação da ERP_MD04. Obrigatórias: Material, Elemento MRP, Entrada/Necess., Data rem./fim base e MRP controller; cabeçalhos em português ou inglês; as outras colunas são ignoradas. A linha de total sem material é descartada, as quantidades perdem o sinal, datas ISO são lidas com o ano primeiro e datas em texto com o dia primeiro |
| Estoque do depósito (ERP_LQUA) | `LGNUM, LQNUM, MATNR, WERKS, LGORT, CHARG, BESTQ, GESME, VERME, MEINS, LGTYP, LGPLA` (ou os nomes em inglês) |
| Tabelas ERP | Um cartão por tabela: `ERP_MAPL, ERP_PLKO, ERP_PLAS, ERP_PLMZ, ERP_STPO` (obrigatórias), `ERP_PLPO, ERP_CRHD` (operações e centros de trabalho), `ERP_MAST`, `MAKT` (descrições), `T001L` (depósitos), `PVBE` (áreas de abastecimento). Cada carga substitui a anterior da tabela; a MAKT é mesclada |
| PKHD e PKPS | Ciclos de controle e cartões kanban do ERP (seções 8 e 16) |
| Atributos de materiais | Abre uma janela de revisão antes de gravar |
| Tempos de ciclo | Colunas `Material` e `TC` (minutos por peça, vírgula decimal aceita) e, opcional, `MAE`: com MAE a linha grava o tempo de ciclo do material naquela máquina, e um material com tempo por MAE só roda nessas máquinas |
| Histórico de OEE | Um arquivo SQLite (.db) por mês (seção 17) |
| Metas diárias por processo | Planilha *Metas MAP - Power BI* ou *METAS* (seção 18) |
| Apontamentos ERP (ERP_MSEG) | Extração crua da ERP_MSEG (seção 21) |

- Arquivos grandes são lidos em segundo plano (`python-calamine`); o andamento fica na tabela `import_jobs`, então qualquer thread responde o status.
- A lista de materiais é reconstruída sozinha quando uma carga completa as cinco tabelas obrigatórias.
- Os campos de usuário do ERP (`AENAM*`, `ERNAM`, `ANNAM`, `USNAM`, `UNAME`, `VERAN`) são descartados antes de gravar.

**O que cada grupo substitui:**

| Quem importa | O que é substituído |
|---|---|
| Administrador ou grupo com *Todos os departamentos* | A tabela inteira |
| Grupo de departamento sem famílias marcadas, ou gestor do departamento | As linhas do seu departamento: ERP_MD04 pelos controladores MRP do departamento, ERP_LQUA pelos materiais, o resto por material ou máquina. Linhas de outros departamentos no arquivo são ignoradas e contadas no registro. O arquivo deve trazer todos os controladores do departamento |
| Grupo de famílias | Só as linhas dos materiais das suas famílias e dos componentes deles na lista técnica |
| Grupo sem departamento | Nada |

Na importação de atributos de materiais e de tempos de ciclo, linhas de materiais de outro departamento são recusadas com o motivo. *Administração › Permissões de importação* define quais grupos carregam cada cartão (seção 22).

## 7. Lista de materiais (BoM)

A BoM é montada só a partir das tabelas ERP importadas; a plataforma não chama nenhuma interface do ERP.

- **Caminho:** material → `ERP_MAPL` → roteiro (tipo **N**) → `ERP_PLAS` → `ERP_PLMZ` (operação → item) → `ERP_STPO` (componente, quantidade e unidade; só categoria **L**). O centro de trabalho vem de `ERP_PLPO` → `ERP_CRHD`. Planos de inspeção (tipo Q) são ignorados.
- **Materiais sem roteiro:** com a **ERP_MAST** (`MATNR, WERKS, STLAN, STLNR, STLAL`) e a ERP_STPO completa, os materiais sem roteiro (disco "R", peças tratadas e pré-usinadas) ligam-se aos componentes da lista da ERP_MAST (uso 1 primeiro, depois 3, depois a menor alternativa), sem operação. Quem tem roteiro mantém as ligações do roteiro.
- **Elos da ERP_MD04:** uma necessidade dependente (NecDep) ou reserva (ResOrd) com "PEÇA /ordem" liga a peça ao componente. Esses elos aparecem com a marca **ERP_MD04** e sem quantidade, na lista de materiais, na tela do material, nos Kanbans no ERP e no fluxo de estoque.
- **Validade:** só valem as versões válidas na data escolhida (padrão: hoje) e sem marca de eliminação; **Reconstruir** com outra data mostra a BoM daquele momento.
- **Tela** (`/bom`): abre vazia; pesquise um ou mais materiais (código ou palavras da descrição) ou escolha a série do disco. *Descendente* lista pai → componentes; *Ascendente* lista onde o material é usado. 10 árvores ou 50 relações por página.
- **Descrições:** material cadastrado > MAKT (texto em português; outro idioma só sem texto nenhum) > necessidades > texto do roteiro. `/materials/missing-descriptions` lista o que falta e exporta para Excel.
- **Tela do material** (`/material/<código>`): dados cadastrados, estoque (livre e bloqueado), demanda, roteiros, operações, componentes e onde é usado. **Centros de trabalho** (`/work-centers`): centros da ERP_CRHD e as operações que os usam.

## 8. Tamanho nominal, série dos componentes e AAP

**Tamanho nominal.** Tamanhos válidos: 18, 28, 45, 60, 71, 72, 85 e 100.

1. Primeiro número depois de `A10V`, `A10F` ou `A10C` (`A10V63 LH` → 60, `A10V O 45 DFR` → 45).
2. Senão, o número antes da `/` (`A10V O 60/52R` → 60).
3. Em descrições A10 sem resultado, qualquer número válido do texto.
4. Descrições com `VNO` ou `CNO` usam a tabela 100→85, 63→45, 60→45, 85→60, 45→28, 72→45, 71→45, 28→18, 41→28; sem elas, 63 vale 60.
5. Só materiais com roteiro são classificados; quem não tem tamanho na descrição herda o do material mais próximo acima na BoM (também pelos elos da ERP_MD04).

**Série dos componentes (Disco 5X e Disco 3X).** O primeiro número depois da "/" da descrição decide (`A10V 71/32R` → 3X, `A10VNO 45/52L` → 5X). A série desce pela BoM para o tratado, o pré-usinado e a matéria-prima (não para pinos, parafusos e arruelas) e sobe para a peça sem série feita do disco. Uma matéria-prima das duas séries mostra `3X/5X`. O selo aparece em todas as telas que mostram componentes; borda contínua indica série escrita na descrição e borda tracejada, série vinda da BoM. Nada é gravado: a série é calculada e fica em memória até o banco mudar.

**AAP (área de abastecimento de produção).** Todo material com roteiro mostra a AAP (campo `PRVBE`) num selo ao lado do tamanho nominal. A **PKHD** liga cada material à sua área (`material_supply_area`), a **PVBE** dá o nome da área, o depósito e o planejador MRP, e a **T001L** dá o nome do depósito. Áreas com ciclo kanban vêm primeiro; dois selos são escritos e o resto vira `+n`.

## 9. Dados mestres

- **Materiais** (`/materials`): descrição, controlador MRP, família, tempo de ciclo (min/peça), peças por cartão, lot size, demanda mensal. Filtros por tamanho nominal, AAP, série, máquina, loop e controlador MRP. Exportação para Excel. Na edição do material, a seção **Tempo de ciclo por MAE** guarda um tempo para cada MAE em que a peça roda: com ela preenchida, a peça só roda nessas MAEs, cada uma com o seu tempo, e a folha de OEE, os indicadores, o simulador de turnos, a distribuição nas máquinas e o cálculo kanban usam o tempo da MAE; sem ela, o tempo de ciclo do material vale em qualquer MAE. Linhas de MAEs de outro departamento aparecem só para leitura.
- **Máquinas** (`/machines`): loop, área, departamento, OEE base (meta de OEE da máquina) e situação.
- **Tamanhos por máquina** (`/machine-sizes`): os tamanhos nominais que cada máquina executa, as tags 3X/5X das máquinas de componentes (sem tag aceita todas) e, em `/machine-sizes/<máquina>/setup`, os minutos de setup de cada troca de tamanho. Salvar redistribui na hora os materiais do mês nas máquinas.
- **NPK e lot size** (`/npk-rules`): regras por família, tamanho nominal opcional e subcategoria opcional (3X/5X). Vale a regra mais específica: tamanho + subcategoria, tamanho, subcategoria, família. As regras são gravadas nos materiais ao salvar e antes de cada distribuição, cálculo e sequenciamento. Um material marcado **NPK e lot size próprios** nunca é alterado. O lot size não pode ser menor que o NPK.
- **Dispositivos** (`/devices`): família, tamanho nominal, quantidade e máquinas opcionais. Um tamanho roda em no máximo tantas máquinas quantos dispositivos livres ele tem; quantidade 0 bloqueia o tamanho; tamanho sem dispositivo não é limitado.
- **Loops** (`/loops`): número, descrição, família e controladores MRP (vários, separados por vírgula).
- **Parâmetros** (`/parameters`): por máquina, loop e mês: POT, RT1 a RT6, setup e flutuação da demanda. O **OEE (%)** e a **puxada máxima** são compilados dos dados de OEE dos últimos 3 meses (seção 17): OEE = peças boas dos intervalos com meta ÷ soma das metas; puxada máxima por turno e total = o maior número de peças boas num turno e num dia. Máquina sem dados de OEE usa o OEE base.
- **Calendário de produção** (`/pot-calendar/<máquina>/<loop>/<mês>`): dias e minutos produtivos da máquina.

## 10. Demanda e saldo

- **Demanda mensal:** a sincronização soma os elementos MRP **ResOrd, NecDep, SolCnt, OrdCli, SolOpl, PrgRem** da ERP_MD04 por mês do ano escolhido em `materials.demand_01..12` e cria o material quando ele ainda não existe. Roda depois de cada importação da ERP_MD04 ou com *Atualizar a demanda pelas necessidades*. Meses sem demanda ficam vazios.
- **Material acabado:** só material acabado entra no cálculo, na distribuição, nos cartões, na Programação e na Linha do tempo. A regra fica em *Administração › Material acabado* (seção 22); a regra padrão aceita os números que começam com **90 ou 91** (as letras da frente são ignoradas) e deixa de fora as peças cuja descrição indica material em processo (UNFINISHED, TRATADO, TREATED, PRÉ-USINADO, PRE MACH&…).
- **Estoque livre:** só conta o quant com *Cat. estoque* (BESTQ) vazio; Q, S e R ficam bloqueados e fora de todos os cálculos.
- **Saldo:** estoque livre do material mais o estoque livre dos materiais **tratados e pré-usinados abaixo dele na BoM** (até 2 níveis abaixo, só componentes com descrição de tratado ou pré-usinado). A quantidade na lista técnica converte as peças, e um componente que serve a vários acabados do mesmo cálculo é dividido igualmente.
- **Demanda líquida:** demanda do mês avaliado + backlog (necessidades em aberto com data anterior, até o primeiro dia do mês avaliado) − saldo. O saldo cobre as necessidades em ordem de data: backlog, linhas até o mês, depois o mês. Só o que o saldo não cobre é produzido.

## 11. Cálculo de kanban

A tela **Cálculos** (`/calculations`) calcula por loop ou por máquina, seguindo o *Implementation Guideline Consumption Control*. Glossário: **NPK** peças por cartão · **TC** tempo de ciclo · **POT** tempo de operação planejado · **TT** takt time = POT ÷ necessidade do período · **RT** tempo de reposição · **WA** maior retirada dentro de um RTloop.

- **Classificação:** Pareto do tempo planejado (demanda × TC): os materiais que juntos ocupam 80 % (70 a 90 %, em *Regra de runner*) são Runners, os demais Exóticos, e sem demanda é *Sem demanda*. A regra de participação mínima (≥ 3 % da demanda) também pode ser escolhida. Um runner tem sempre um cartão cheio de NPK; um material cuja demanda líquida é menor que o NPK vira Exótico.
- **RTloop** = RT1 + … + RT6, com RT5 = passagem da primeira peça + (NPK − 1) × TC.
- **RE** = RTloop ÷ (TT × NPK) · **LO** = LS ÷ NPK − 1 (nunca negativo).
- **WA** = maior retirada planejada dentro de um RTloop (demanda datada, só dias produtivos), nunca abaixo da puxada máxima total × dias produtivos de um RTloop × fatia do material, limitada à demanda do mês. **WI** = WA ÷ NPK − RE − LO, nunca negativo.
- **SA1** = RTloop-delta ÷ (TT × NPK), com o RTloop-delta = maior perda de OEE acumulada num RTloop no histórico (últimos 60 dias, mínimo 10, sem setup); sem histórico, (1 − OEE) × RTloop. **SA2** = desvio × WA ÷ NPK, com o desvio do parâmetro *Flutuação da demanda* ou o desvio mês a mês (limitado a 30 %).
- **K** = RE + LO + WI + SA, arredondado para cima, no mínimo 1. **MAX** = K cartões; **MIN** = cartões de SA (mínimo 1).
- **Capacidade:** uso = (demanda × TC + setups) ÷ (POT × OEE). O cálculo nunca planeja mais de 100 %: as demandas são reduzidas na proporção e a tela avisa a necessidade real.
- **Exótico (MTO):** um cartão por NPK de demanda, sem mínimo nem máximo; se o cartão ficaria com 70 % ou menos, cartão e lote encolhem para a demanda.
- **Na tela:** colunas *Mês*, *Backlog*, *Saldo*, *WIP* e *Demanda líquida*; debaixo de cada material, a BoM descendente com o estoque livre de cada componente (em verde o que entrou no saldo). Um material dividido entre máquinas mostra a fração. A dica da coluna WA diz se veio do plano ou da puxada máxima.

## 12. Distribuição nas máquinas

**Distribuição nas máquinas** (`/allocation`) distribui os materiais pelas máquinas, sem vínculo manual.

- **Grupo:** uma família e um controlador MRP; as máquinas são as ativas dos loops dessa família com esse controlador.
- **Capacidade:** POT do mês × OEE sem setup. **Carga:** demanda líquida × tempo de ciclo (sem TC, a média do grupo). Um material com tempo de ciclo por MAE só vai para essas máquinas, e a carga em cada uma usa o tempo dela.
- **Colocação:** primeiro os materiais que cabem em menos máquinas e os de maior carga, na máquina que aceita o tamanho nominal, a subcategoria e tem dispositivo livre, e que termina com o menor uso, contando um setup quando o tamanho é novo.
- **Divisão:** quando nenhuma máquina tem espaço para o material inteiro, as máquinas com mais capacidade livre recebem cartões inteiros (múltiplos do NPK); cada parte conta o seu setup e aparece com a etiqueta **Dividido**.
- **Nunca acima de 100 %:** o que não cabe aparece como "não planejado"; todo material com necessidade recebe pelo menos um cartão.
- **Coberto pelo saldo:** quando o saldo cobre toda a necessidade, o material mantém uma máquina, sem carga, sem setup e sem dispositivo.
- **Sem máquina:** o material que nenhuma máquina aceita aparece com o motivo.
- A distribuição é refeita sozinha quando materiais, demanda, estoque, listas técnicas, tamanhos, parâmetros, o calendário ou a regra de material acabado mudam.

## 13. Sequenciamento

**Sequenciamento** (`/sequencing`) mostra os cartões de cada família num quadro de gestão de produção. Nada é calculado antes de escolher a família.

- **Data de necessidade:** o saldo cobre as primeiras peças da demanda acumulada; o cartão *j* é necessário na primeira data em que a demanda acumulada passa de `saldo + j × NPK`. Cartões sem necessidade no horizonte vão para o fim.
- **Caixa de correio:** cada família tem uma caixa de correio kanban no topo; todo cartão começa nela e é arrastado para a rampa de qualquer máquina da família que aceite o tamanho, a subcategoria e tenha dispositivo livre. *Devolver todos os cartões à caixa de correio* limpa o quadro do mês.
- **Rampas:** cada máquina tem uma rampa de 12 caixinhas (vermelho = MAX, amarelo = MIN); cada caixinha leva até 5 cartões. Onde o tamanho nominal muda, uma marca laranja mostra o setup em minutos.
- **Cartão:** miniatura do cartão VDA 4902 (runner amarelo, exótico rosa) com os campos da planilha *Cartão Kanban*. O campo **(4) Cliente** é o código do supermercado, pela família e etapa. Clicar no cartão abre a gaveta com o código de barras, a necessidade, o saldo, o detalhamento RE/LO/WI/SA e o **BoM down** (até 4 níveis).
- **Navegação:** resumo da seleção, filtros por status, busca (atalho `/`), *Próximos na saída*, setas do teclado e Esc. As animações respeitam o pedido de movimento reduzido do sistema.

## 14. Linha do tempo e Programação

**Linha do tempo** (`/timeline`): demanda por material e dia, com as colunas de atraso. Clicar numa data mostra só os materiais com demanda nela; clicar numa célula abre o detalhe do dia com as notas.

**Programação** (`/schedule`): por controlador MRP, as demandas em ordem de necessidade (atrasadas primeiro), como *Montagem* (ResOrd, NecDep, SolCnt, OrdCli, SolOpl) ou *Exportação* (PrgRem). O saldo cobre as primeiras peças; o restante é *A produzir*.

- **Produzido:** cada linha tem o campo da quantidade produzida, salvo ao sair do campo ou com Enter. A coluna **Falta** mostra *A produzir* − produzido; em 0 a linha fica riscada e sai dos totais. Campo vazio ou 0 apaga a marca. A marca fica guardada para a linha (controlador, material, data e tipo) e só sai quando a linha deixa de existir.
- **Excedente:** um produzido acima do *A produzir* cobre as próximas linhas do mesmo material (por data; no mesmo dia, montagem antes de exportação), com as marcas "Coberta pelo excedente de …" e "Excedente: …".
- **Notas:** cada linha tem notas de até 2000 caracteres com motivo opcional (falta de matéria-prima, máquina parada, ferramenta ou dispositivo, qualidade, mão de obra, prioridade alterada, outros). A nota fica presa ao material e à data e aparece também na Linha do tempo. Quem pode alterar a Programação altera ou apaga as notas.
- **Coluna Tipo:** aparece só para os controladores marcados em *Administração › Coluna Tipo por MRP*.

## 15. Caixas virtuais e recebimento

- **Caixas virtuais** (`/schedule/boxes`): por material, as linhas com peças para colocar em caixas (o produzido na linha, o coberto pelo excedente e o produzido acima de toda a demanda), menos o que já está em caixas. Marque as linhas, informe as **peças por caixa** e confira a prévia ("3 caixas (2 × 25 + 1 × 10)"). *Juntar materiais diferentes na mesma caixa* põe as peças de vários materiais na mesma caixa. Até 500 caixas por vez.
- **Número de série:** 10 dígitos, o ano mais uma sequência anual de 6 dígitos (ORDER-DEMO-001), reservado na mesma transação e com índice único; nunca se repete.
- **Etiqueta:** código de barras Code 128 do número de série, o número em letras grandes, materiais, peças, controlador MRP e linhas.
- **Cancelar:** uma caixa aguardando recebimento pode ser cancelada; as peças voltam ao restante.
- **Recebimento de caixas** (`/schedule/receiving`): confirma as caixas uma a uma, várias marcadas ou pela leitura da etiqueta com um leitor de código de barras, com uma observação opcional. Quem pode confirmar um recebimento pode desfazê-lo.
- **Notas da caixa:** a janela mostra as notas das linhas da Programação dos materiais da caixa e a observação do recebimento (*Nota da caixa*), só para leitura.
- **Liberação por controlador:** as abas de caixas aparecem só para os controladores marcados em *Administração › Caixas por MRP* (nunca salvo = todos), e o servidor recusa as ações dos outros.
- **Acesso:** *Administração › Acesso às telas* tem o grupo *Abas da programação* com uma linha para notas, caixas virtuais e recebimento.

## 16. Kanbans no ERP

**Kanbans no ERP** (`/ERP-kanbans`) compara os kanbans calculados com os parametrizados no ERP. A **PKHD** traz os ciclos de controle (BEHAZ = número de kanbans, BEHMG = peças por kanban; só categorias K e I) e a **PKPS** os cartões e o status. O resultado por material é: igual ao ERP, adicionar ou remover kanbans, alterar as peças por kanban, não está no ERP ou não calculado. Abaixo de cada material aparece a BoM descendente com os componentes que têm roteiro. Nada é comparado antes de escolher uma família, um loop, uma AAP ou um material. Exporta para Excel.

## 17. Folhas de OEE

**Folhas de OEE** (`/oee`) substituem a planilha de OEE por máquina e mês.

1. Escolha a máquina e o mês e abra o dia (`/oee/<máquina>/<AAAA-MM-DD>`); *Folha de hoje* vai direto.
2. A folha tem os três turnos (3º, 1º e 2º) em slots de horário (padrão: 22:10–05:05, 05:00–14:48, 14:40–00:09).
3. Em cada slot: até cinco part numbers (quantidade de *Administração › Parâmetros do sistema*) com peças boas e não conformes, parada programada e motivo, minutos de setup, técnicos e organizacionais com motivo, ferramenta quebrada e observação. No fim, a quantidade de pessoas por cargo e turno e as observações. O Processo do cabeçalho vem da área da máquina.
4. Cada mudança é salva logo depois que o operador para de digitar ("Salvo hh:mm:ss"); se a conexão falhar, o texto fica na tela e o salvamento é tentado de novo depois de 5 segundos.

**Cálculos:** TC ponderado = Σ(TC × peças) ÷ peças (sem peças, a média simples dos part numbers) · Meta = (minutos do slot − parada programada) ÷ TC ponderado · OEE = peças boas ÷ meta · Desempenho = 1 − (minutos perdidos + Σ TC × peças) ÷ minutos disponíveis. Um slot com part number conta mesmo sem peças. Cores: verde ≥ 85 %, âmbar ≥ 60 %, vermelho abaixo (limites de *Parâmetros do sistema › OEE e indicadores*). Linha, total do turno e indicadores do dia são recalculados enquanto se digita. O TC de cada part number é o da MAE da folha quando o material tem tempo de ciclo por MAE.

**Configurações de OEE** (`/oee/settings`): slots de cada turno (para todas as máquinas ou para uma) e listas de motivos. A visão do mês mostra a OEE por turno e dia; *Exportar o mês* baixa um Excel.

**Histórico de OEE:** em Importações, um arquivo SQLite (.db) por mês com as tabelas de uma linha por máquina, dia, faixa e part number (`oee_consolidado_unificado` e `oee_consolidado_<máquina>`). Carregar um mês de novo substitui o mês inteiro; um arquivo com dois meses é recusado. Linhas repetidas contam uma vez. O arquivo é lido, os dados vão para o MySQL e o arquivo é apagado. Um arquivo pode ter até 200 MB e 2.000.000 de linhas.

## 18. Metas de peças e áreas

- **Áreas** (`/areas`): agrupam máquinas (uma máquina em no máximo uma área), dão o Processo e o PDCL aos indicadores e à folha de OEE e recebem um departamento.
- **Metas de peças** (`/oee/goals`): a meta de peças boas por dia de uma área. Escolha área, ano e mês e digite cada dia; *Preencher os dias* (segunda a sexta, segunda a sábado, fim de semana) e *Limpar o mês* ajudam. Dia vazio não tem meta; 0 é meta de zero peças.
- **Importar do Excel:** planilha *Metas MAP - Power BI* (Data + uma coluna por área) ou *METAS* (Data, Processo, Meta diária). Cada coluna é associada à área pelas palavras, sem diferenciar maiúsculas e acentos; nomes ambíguos ou desconhecidos são salvos como escritos e o registro avisa. Uma célula vazia não muda a meta.
- O administrador altera todas as áreas, o gestor só as do seu departamento ou família, e os operadores só veem.

## 19. Indicadores de produção

As abas dos indicadores ficam na barra do topo: Produção (Usinagem), Produção (Montagem e Teste), Produção Mensal, Setup (Montagem), Necessidades, Apontamentos, Simulador de turnos, Painel de TV e Carrosséis.

- **Produção:** filtros de mês, dias, linha de produto (PDCL), processo e máquina, em cascata. Medidores de **OEE por máquina** (ponteiro na OEE, marca na OEE base da máquina; clicar filtra a página), com um **Total** ponderado por processo antes das máquinas do processo: com dois processos na seleção há dois medidores de OEE total (um processo com uma máquina só não tem Total, e as máquinas sem processo dividem um *Total*) e de **Peças boas** contra a meta até ontem. Gráfico diário de peças boas com as não conformes e a linha tracejada da meta ligando todos os dias, com o dia de hoje destacado. Tabela por part number e matriz Hora × máquina com peças, OEE, setup e perdas.
- **Um processo:** barras empilhadas por turno, com as peças boas do turno escritas dentro de cada cor (quando cabem), e a linha da meta do processo. Com o mouse sobre a cor de um turno, a dica mostra as peças boas do turno, a meta do dia e o **share do turno** na meta do dia (peças boas do turno ÷ meta do dia); num dia sem meta, a dica avisa *Sem meta para este dia.* A dica do dia mostra também o share de cada turno e do total.
- **Vários processos na seleção (2 a 6, limite de *Parâmetros do sistema*):** cada processo tem a sua barra de peças boas, a sua barra estreita de não conformes e a sua linha tracejada de meta, todas na cor do processo; o medidor vira **Peças boas por processo**, um por processo contra a própria meta até ontem. Peças e metas de processos diferentes nunca são somadas. A dica de cada dia mostra as peças e a meta de cada processo.
- **Mais de 6 processos:** o gráfico soma as peças, a linha de meta usa a maior meta entre os processos do dia (processo sem meta no dia conta 0) e um aviso pede para escolher até 6 processos no filtro.
- **Mensal:** abre no mês da página; outros meses entram pela lista. Gráfico do ano com as somas por dia feitas pelo banco.
- **Setup (Montagem):** total de setup, número de trocas e tempo médio por dia.
- **Origem dos dados:** folhas de OEE e histórico importado; máquina e dia com folha usam só a folha. O processo de cada máquina vem da área, do arquivo carregado ou de *Administração › Máquinas e processos*, que vale mais que os dois.
- **Painel de TV** (`/indicators/tv`): a produção da usinagem ou da montagem em tela inteira, sem o menu, para deixar ligada numa TV 24 horas por dia. Abre pelo botão **Painel de TV** das páginas de produção, que leva junto o filtro, ou pela aba do topo. Mostra os medidores de OEE e de peças boas e o gráfico do mês corrente.
- **Tempo real no painel:** a cada 10 segundos o painel pergunta ao servidor se algo mudou nas folhas de OEE, no histórico de OEE, nas metas, nas áreas, nas máquinas ou nos processos; quando mudou, troca só os números, os medidores e o gráfico, sem recarregar a página e sem perder o filtro. A cada 5 minutos, e na virada do dia, atualiza de qualquer forma. *Ao vivo* mostra a hora da última atualização; sem rede, os números ficam na tela, o aviso muda para *Sem conexão, tentando de novo* e o painel tenta de novo com intervalos maiores, até 1 minuto.
- **Filtros e botões do painel:** **Filtros** abre área, linha de produto, processo e máquina; o filtro fica no endereço da página, então salve a página como favorito no navegador da TV. Os botões voltam aos Indicadores, trocam o tema e ligam a **Tela cheia**; eles e o ponteiro do mouse somem depois de 6 segundos sem movimento. A hora e a data são as da planta. Onde o navegador permite, a tela não apaga sozinha.
- **Login da TV:** quando a sessão de login vence, o painel recarrega a página sozinho para entrar de novo (no máximo uma vez a cada 10 minutos). No navegador da TV, responda **Sim** em *Continuar conectado?* no login da Microsoft para que isso aconteça sem pedir a senha.
- **Tempos do painel:** os 10 segundos, 5 minutos, 1 minuto, 6 segundos e 10 minutos acima e a altura do gráfico são os padrões de *Administração › Parâmetros do sistema › Painel de TV e carrosséis*; as TVs abertas passam a usar os valores novos na próxima atualização, sem ninguém mexer nelas.
- **Carrosséis** (`/indicators/carousels`): a lista dos carrosséis ativos, com o número de slides; **Abrir o carrossel** leva à tela da TV (`/indicators/carousel/<n>`), em tela inteira como o Painel de TV. Os slides passam um depois do outro, cada um pelo seu tempo, com uma barra que mostra quanto falta; os pontos embaixo mostram o slide atual e levam a qualquer um, e **Anterior**, **Pausar**/**Continuar**, **Próximo** e as setas do teclado também trocam o slide. Os números se atualizam como no Painel de TV: a página pergunta ao servidor se algo mudou, troca os números no lugar e continua no mesmo slide. Quando o administrador muda o carrossel (slides, ordem, filtros ou tempos), a TV recarrega a página sozinha. Hora da planta, *Ao vivo*, tema, tela cheia, ponteiro escondido e login da TV funcionam como no painel. Um slide sem dados no período avisa *Ainda não há dados de produção para este slide* e mostra os números sozinho quando as folhas de OEE são preenchidas. Os carrosséis são montados em *Administração › Carrosséis de indicadores* (seção 22).
- **Simulador de turnos** (`/indicators/shifts`): mostra o impacto de retirar um ou mais turnos de uma máquina e quanto os outros turnos teriam que absorver, com a escolha de quais turnos de quais máquinas recebem as peças. Filtros: **Do mês** e **Até o mês** (sem escolha, os meses completos antes do atual: 2 no padrão de *Parâmetros do sistema › Simulador de turnos*; até 12 meses), linha de produto e processo. Cada processo tem o seu bloco, e peças, metas e OEE de processos diferentes nunca são somados.
- **Números do processo, por dia produtivo** (dia com produção no processo): **Peças boas por dia**, **OEE do processo**, **Meta por dia** (média das metas diárias de *Metas de peças* nos dias com meta), **Demanda por dia (ERP)** e **Capacidade por dia**, com quanto a capacidade cobre a meta e a demanda. A demanda é a demanda mensal das necessidades do ERP (seção 10) das peças feitas no processo, dividida pelos dias produtivos de cada mês, ou pelos dias com meta quando forem mais (num mês que ainda não terminou); uma peça sem produção no período conta para o processo da sua máquina em *Materiais*, e os meses usados aparecem embaixo do número.
- **Capacidade, OEE limite e folga:** a capacidade de um turno é o que ele faria no **OEE limite** nas horas em que já trabalhou: as peças a 100 % (tempo disponível ÷ tempo de ciclo, como na folha de OEE) × OEE limite, ou o que já fez, se for mais. O OEE limite é o maior entre o valor de *Parâmetros do sistema › Simulador de turnos* (85 % no padrão) e o OEE meta da máquina; o campo **OEE limite (%)** troca o limite só na simulação aberta. A **folga** é o que o turno ainda consegue fazer até o OEE limite.
- **Retirar turnos e escolher quem absorve:** marque **Retirar turno** nas linhas da tabela; vários turnos podem ser retirados de uma vez. As peças boas de cada turno retirado vão para os outros turnos do mesmo processo com tempo de ciclo, cada um na proporção da sua folga e sem passar do OEE limite; a folga dada a um turno retirado não é dada de novo a outro. Para escolher os responsáveis, marque **Recebe peças** nos turnos que vão absorver: num processo com algum turno marcado, só os turnos marcados recebem as peças, também os da mesma máquina do turno retirado, e os outros aparecem como *Não marcado*; um turno retirado não recebe peças. Num processo sem turno marcado vale **Quem absorve**: *Outras máquinas do processo* deixa de fora os turnos da mesma máquina e *Todos os turnos do processo* inclui todos. O que não cabe na folga é o **déficit**. Uma peça com tempo de ciclo por MAE só vai para as MAEs que têm tempo para ela ou que já a fizeram no período, e as peças são convertidas pelo tempo de ciclo da MAE que recebe: a folga é medida no tempo de cada turno, e uma peça que nenhuma outra MAE faz entra no déficit.
- **Resultado da simulação:** a faixa com os *Turnos retirados na simulação* e os *Turnos escolhidos para absorver*; **Peças a redistribuir por dia**, **Absorvidas por dia** (com a parte das peças), **Déficit por dia** (também em turnos de produção por dia e com as peças que nenhuma outra MAE faz) e **OEE dos turnos que absorvem** antes → depois, com o OEE que todos os turnos que podem absorver (os marcados em **Recebe peças**, quando houver) precisariam para absorver tudo; peças boas, capacidade e cobertura da meta e da demanda aparecem como antes → depois. Na tabela: turno com os dias trabalhados embaixo, peças boas por dia, share da meta do dia, OEE, OEE limite, folga por dia, as marcações **Retirar turno** e **Recebe peças** (linhas retiradas em vermelho e marcadas para receber em azul), mudança por dia, **OEE necessário** (barra com o OEE atual, o acréscimo e a marca do limite) e a **Situação**: *Retirado*, *Absorve*, *No limite*, *Sem folga*, *Não marcado*, *Não faz a peça*, *Mesma máquina*, *Sem tempo de ciclo* ou *Sem turno*. O gráfico mostra as peças boas por dia de cada máquina por turno, o absorvido em cima e o retirado ao lado.
- **Origem dos dados do simulador:** folhas de OEE e histórico importado (como nos indicadores de produção), *Metas de peças*, OEE meta das máquinas e demanda mensal das necessidades do ERP. A simulação não grava nada: o endereço da página guarda os filtros e as marcações de **Retirar turno** e **Recebe peças**, e **Limpar a simulação** desmarca todas.

## 20. Indicador de necessidades

**Indicadores › Necessidades** (`/indicators/requirements`) tem uma página por família, configurada em *Administração › Famílias (necessidades)* (nome, colunas, família dos materiais, série do disco, AAP vinculada, ordem, ativa e grupos do AD que a veem).

- **Colunas:** Backlog, CW, CW+1, CW+2 (semanas de segunda a domingo), estoque nos depósitos da família, **Visual** (Abaixo, Dentro, Acima ou Exótico) contra Mínimo e Máximo e o estoque ao longo da cadeia OSU1 a OSU4 (tratado, usinado, serrado, matéria-prima), montada pela BoM e completada pela ERP_MD04.
- **Mínimo e máximo:** do cálculo de kanban de cada loop no mês da sua última configuração de parâmetros (o cabeçalho diz o mês); um material dividido soma as partes. Os filtros de ano e mês só filtram as necessidades.
- **Sem cartões no mês:** soma = backlog + resto do mês + 2 meses seguintes; média = soma ÷ 3; dia = média ÷ 20; mínimo = 4 dias e máximo = 7 dias, arredondados para cima até par. Aparece com **≈**. Abaixo de 5 % da soma da página, o material fica Exótico. Esses números são os padrões de *Parâmetros do sistema › Indicador de necessidades*, onde ficam também os depósitos das colunas, as posições das páginas e as descrições e os elementos MRP deixados de fora.
- **AAP da família:** com AAP, só aparecem os materiais com ciclo de controle nela.
- **Acesso:** família sem grupos é vista por todos que abrem o indicador; com grupos, só pelos membros.

## 21. Apontamentos

**Indicadores › Apontamentos** (`/indicators/confirmations`) compara as peças apontadas no ERP (ERP_MSEG) com as peças boas do OEE, por máquina, dia e part number (diferença = ERP − OEE), com as maiores diferenças primeiro. A máquina de cada linha da ERP_MSEG vem do OEE (a máquina que registrou o material no dia, senão a que mais o registrou, senão a cadastrada); carregue o histórico de OEE antes.

## 22. Administração

**Administração** (`/admin`) é só para superadministradores. Toda alteração vai para o log de auditoria e vale sem nova publicação.

| Aba | Função |
|---|---|
| Visão geral | Grupos, plantas, regras, últimas alterações e atalhos |
| Grupos | Grupos internos e criados, Object ID, poderes, departamentos, famílias, plantas e *Grupos do AD sem vínculo* (seção 3) |
| Departamentos e famílias | Departamentos, famílias e controladores MRP (seção 2) |
| Acesso às telas | Matriz tela × grupo: Padrão, Sem acesso, Ver ou Editar |
| Permissões de importação | Matriz cartão × grupo das Importações; sem escolha vale a regra padrão |
| Filtros por campo | Valores permitidos e exibição de cada filtro (família, depósito, controlador MRP, cliente, processo, linha de produto, loop, máquina, elemento MRP), por tela e grupo; vale também para as exportações |
| Famílias (necessidades) | Páginas do indicador de necessidades (seção 20) |
| Máquinas e processos | Processo e PDCL de cada máquina nos indicadores, inclusive as que só existem no histórico de OEE |
| Material acabado | Regra que decide o que é material acabado (veja abaixo) |
| Caixas por MRP | Controladores liberados para as caixas virtuais (seção 15) |
| Coluna Tipo por MRP | Controladores que mostram a coluna Tipo (seção 14) |
| Plantas | Plantas, planta padrão e fuso horário |
| Vínculos com planta | Põe materiais, máquinas, loops e áreas numa planta |
| Parâmetros do sistema | Limites, prazos, listas e palavras de negócio usados pelas telas (veja abaixo) |
| Carrosséis de indicadores | Sequências de slides de indicadores para as TVs (veja abaixo) |
| Terminal | Log de execução ao vivo (seção 23) |
| Configurações | Aviso no topo, rodapé, retenção, data e hora |
| Simular um grupo | Mostra a plataforma como os membros de um grupo a veem; nada pode ser alterado até *Encerrar a simulação* |

**Material acabado** (`/admin/finished-materials`): a regra que decide quais materiais são produtos acabados, usada em Cálculos, Sequenciamento, Distribuição nas máquinas, Linha do tempo e Programação.

- **Campos:** prefixos do número (até 30, separados por vírgula), *Ignorar as letras no início do código* (R902… é lido como 902…), outras expressões (até 30, uma por linha; `*` vale por quaisquer caracteres e `?` por exatamente um, com pelo menos duas letras ou dígitos), palavras de material em processo (até 60; maiúsculas, minúsculas e acentos não importam) e as listas de materiais sempre acabados e nunca acabados (até 500 cada, com ou sem as letras do início).
- **Ordem:** lista nunca acabado › lista sempre acabado › palavra de material em processo na descrição (não acabado) › prefixo › expressão; qualquer outro material não é acabado.
- **Verificar um material** explica, com a regra salva, por que um código é ou não acabado; **Materiais conhecidos** conta os acabados do cadastro de materiais e das necessidades (ERP_MD04).
- **Salvar:** valores errados são recusados e nada é salvo; a regra precisa de pelo menos um prefixo, uma expressão ou um material sempre acabado. Depois de salvar, a tela lista os materiais que passaram a ser acabados e os que deixaram de ser, e a distribuição e os cálculos usam a nova regra na hora.
- **Regra padrão,** enquanto nenhuma regra é salva: prefixos 90 e 91, letras do início ignoradas e as palavras de material em processo (UNFINISH, TRATAD, TREATED, PRÉ-USINAD, PRE MACH, MACH&…).

**Parâmetros do sistema** (`/admin/parameters`): os valores de negócio que as telas usam (limites, prazos, listas e palavras) são mudados aqui, sem editar o código nem publicar uma versão nova. A visão geral mostra as 10 seções, quantos parâmetros cada uma tem e quantos estão com valor próprio.

| Seção | O que ajusta |
|---|---|
| Cálculo de kanban | Share da classe Define, faixa aceita do Pareto, dias do histórico de OEE, maior desvio da demanda, dias úteis sem calendário, capacidade nominal e OEE de uma máquina sem valor próprio, e POT e RT1 a RT6 propostos para parâmetros novos |
| Indicador de necessidades | Meses, dias e limites da estimativa (≈), elementos MRP que não são demanda, descrições deixadas de fora, depósitos das colunas e da matéria-prima, posições das páginas de Pintura, válvulas, motores A2F e bombas A10, fatias da pizza e linhas da lista lateral |
| Programação, notas e caixas | Horizontes oferecidos e o horizonte padrão, elementos MRP das linhas de montagem e de exportação, tamanho da nota e limites das caixas virtuais e do recebimento |
| Sequenciamento, rampas e estágios | Dias de urgente e de atenção, palavras de material pré-usinado e tratado, próximos cartões de uma máquina, níveis e componentes da BoM num cartão, posições da rampa, cartões por posição e níveis do saldo e dos líderes de família |
| Dados do ERP e tamanhos | Categorias de kanban (PKHD-RKSTA), áreas de abastecimento por material, níveis e componentes da BoM de um kanban, tamanhos nominais e suas equivalências e palavras dos componentes |
| Palavras de família | Palavras da descrição que dão a família de um material e das necessidades |
| OEE e indicadores | OEE em verde e em amarelo, part numbers por hora da folha de OEE, nova tentativa de salvar a folha, meses das estatísticas de OEE, palavras dos processos de montagem, processos com barra e meta próprias e limites do arquivo do histórico de OEE |
| Painel de TV e carrosséis | Intervalo da consulta, leitura completa, maior espera sem conexão, intervalo entre logins, ponteiro escondido, tempo padrão de um slide e alturas dos gráficos |
| Simulador de turnos | Meses lidos quando nenhum mês é escolhido e o OEE até o qual um turno absorve as peças de um turno retirado (o OEE meta da máquina vale quando é maior) |
| Listas e limites | Linhas por página dos dados mestres e das listas do ERP, linhas de Kanbans no ERP, da prévia de arquivos, da BoM, da consulta SQL, dos vínculos com planta e dos apontamentos, clientes nos filtros, abas guardadas na barra do topo e grupos do AD sem vínculo |

- **Cada parâmetro** mostra o valor em uso, o padrão (*Padrão:*), a unidade e a marca *Valor próprio* quando foi mudado; cada seção diz em que telas os valores são usados (*Usado em:*), com os links.
- **Listas:** um valor por linha (vírgulas também separam); pares no formato `nome = valor`, um por linha. Campo vazio volta ao padrão.
- **Salvar parâmetros** confere todos os campos da seção antes de gravar. Um valor que não é número, que precisa ser inteiro ou que está fora da faixa não salva nada: a tela avisa *Nada foi salvo. Corrija os campos abaixo.* e cada campo diz o que corrigir, com o valor digitado. A seção confere também os valores entre si: o OEE em amarelo começa abaixo do OEE em verde, o horizonte aberto por padrão é um dos horizontes oferecidos e os limites mínimos não passam dos máximos.
- **Restaurar os valores padrão** volta a seção inteira aos padrões.
- **Quando vale:** a mudança chega a todas as telas em poucos segundos, sem reiniciar nada (cada serviço recebe os parâmetros com a política de acesso, renovada a cada 5 s); o Painel de TV e os carrosséis abertos passam a usar os tempos novos sozinhos. Cada gravação vai para o log de auditoria.
- **Números deste manual:** os números citados nas outras seções para esses itens (a faixa de 70 a 90 % do Pareto, as rampas de 12 caixinhas com 5 cartões, as notas de 2000 caracteres, as 500 caixas por vez, as cores da OEE, a estimativa das necessidades e os tempos do Painel de TV, por exemplo) são os valores padrão.
- **Fora desta tela:** senhas e segredos, a conexão com o MySQL e o TLS, o login, os Object IDs dos grupos internos e os ajustes de infraestrutura ficam nas variáveis de ambiente (seção 29); o formato dos arquivos do ERP e das planilhas, o SQL e a disposição das telas ficam no código.

**Carrosséis de indicadores** (`/admin/carousels`): os carrosséis que as TVs mostram em *Indicadores › Carrosséis*.

- **Criar:** dê um nome ao carrossel (até 80 caracteres; um nome que já existe, mesmo com outras maiúsculas, é recusado) e adicione os slides, até 40 por carrossel.
- **Carrossel:** nome, *Tempo de cada slide* (5 a 600 s; vazio = o tempo padrão de *Parâmetros do sistema*, 20 s) e *Ativo (aparece em Indicadores › Carrosséis)*. Um carrossel desligado não aparece na lista e não abre.
- **Slide:** indicador, título na tela (vazio = o nome do indicador), área (Usinagem ou Montagem e teste), período, tempo na tela (5 a 600 s; vazio = o tempo do carrossel) e os filtros de linha de produto, processo e máquina (vazio = todos). A tela mostra só os campos que o indicador usa.
- **Indicadores:** Painel completo (OEE por máquina, peças boas e a produção do mês, como no Painel de TV), Produção por dia (peças boas de cada dia por turno, ou por processo, com a linha da meta), OEE por máquina (um medidor por máquina e um total por processo), Peças boas contra a meta (um medidor por processo), OEE por dia (um gráfico por processo contra a meta de OEE), Perdas por máquina (minutos de parada programada, setup e desvios técnicos e organizacionais), Hora por máquina, Part numbers, Produção por mês (usinagem) e Setup por dia (montagem).
- **Períodos:** Mês atual, Últimos 7 dias (dentro do mês), Ontem e Hoje. Produção por dia e OEE por dia mostram sempre o mês atual, e Produção por mês, o ano.
- **Ordem e exclusão:** **Subir** e **Descer** mudam a ordem; **Remover slide** tira um slide; **Excluir carrossel** apaga o carrossel com os slides.
- **Abrir o carrossel** abre a tela da TV numa aba nova, e **Tempos e tamanhos** leva à seção *Painel de TV e carrosséis* dos parâmetros. Toda mudança chega sozinha às TVs abertas (seção 19).

## 23. Auditoria, terminal e retenção

- **Log de auditoria** (*Auditoria e retenção*, só administradores): toda alteração, pedido recusado (401/403) e download de dados, com quando, método, caminho e resultado. Exporta para Excel.
- **Terminal** (`/admin/terminal`): cada tela, ação, erro e início do programa vira uma linha (`app_log`), com filtros por nível, tipo e texto. Endereços de e-mail são mascarados.
- **Retenção:** rotina diária do serviço de atividade; auditoria `RELOWISA_AUDIT_MONTHS` meses (12 por padrão), terminal os dias de *Administração › Configurações* (90 por padrão); botão *Apagar agora os dados vencidos*.

## 24. Privacidade: nenhum dado pessoal

- Nenhum nome, login, e-mail, EDV, endereço IP ou configuração por pessoa é gravado ou mostrado. A barra do topo mostra só os papéis vindos dos grupos.
- O acesso vem só dos grupos do AD: telas, filtros, plantas e departamentos são dados a grupos.
- Notas, marcas de Produzido, caixas, regras de NPK, dispositivos, rampas, processos das máquinas e importações guardam só a data e a hora.
- Códigos de grupos do AD sem vínculo guardam só o código e o último dia.
- A folha de OEE guarda a quantidade de pessoas por cargo, nunca nomes.
- A cada partida cada serviço confere e apaga qualquer dado pessoal encontrado nas tabelas (`forget_people` no `schema.py`).
- O texto livre das notas é o único lugar onde alguém poderia digitar um nome.
- `tests/integration/test_no_personal_data.py` usa o sistema como duas pessoas e confere que nada delas fica no banco.

## 25. Segurança e criptografia

- **HTTPS:** no cloud provider, um pedido em HTTP recebe 301 para HTTPS (menos `/health`), com HSTS.
- **MySQL:** TLS sempre, com o certificado e o nome do servidor conferidos; cada conexão nova confere `Ssl_version` e é recusada sem TLS. `MYSQL_SSL_CA` indica um arquivo de CA próprio. No cloud provider, `MYSQL_SSL=0` é ignorado.
- **Dados armazenados:** o managed relational database cifra dados, backups e logs com AES-256.
- **Quadro Criptografia:** *Administração › Banco de dados* mostra a conexão do navegador, a versão do TLS e a cifra do MySQL, se o servidor exige TLS e os dados armazenados.
- **Cabeçalhos de segurança** em toda resposta: Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy e Strict-Transport-Security.
- **Entre serviços:** principal assinado com HMAC-SHA256, válido por 5 minutos (seção 27).
- **Pedidos de outro site:** um POST com `Origin` de outro domínio é recusado.
- **Senha do banco:** no cloud provider, guardada no Key Vault e lida pela referência `@Microsoft.KeyVault(...)` (`docs/tecnica/DEPLOY.md`).
- **Consulta SQL:** só administradores, um único SELECT, numa transação só de leitura, no máximo 2.000 linhas (limite de *Parâmetros do sistema*).

## 26. Rex, o assistente de ajuda

O **Rex** abre pela aba azul na borda direita de todas as páginas. Ele responde como usar o sistema: primeiro pelos guias passo a passo (cerca de 30 assuntos, nos 4 idiomas, começando pela página atual) e, se não achar, com os trechos desta documentação que mais combinam com a pergunta, com links para as páginas. Nada é gerado e nada sai do programa; o Rex não lê os dados do banco. Limite de 20 perguntas por minuto. Código em `services/assistant/`.

## 27. Arquitetura de microsserviços e gateway

A plataforma tem sete microsserviços atrás de um gateway. Só o gateway é público.

| Serviço | Responsabilidade | Banco |
|---|---|---|
| `gateway` | Entrada única: estáticos, `/health`, HTTPS, cabeçalho de login, roteamento pelo caminho, cabeçalhos de segurança, registro das requisições | nenhum |
| `identity` | Grupos, telas, filtros, plantas, departamentos, famílias, controladores MRP, permissões de importação, configurações, parâmetros do sistema, simulação e a política de acesso | `relowisa_identity` |
| `planning` | Dados mestres, importações ERP, BoM, cálculo de kanban, distribuição, sequenciamento, programação, caixas, linha do tempo e indicador de necessidades | `relowisa_planning` |
| `production` | Folhas de OEE, metas, áreas, indicadores de produção, Painel de TV, carrosséis de indicadores, histórico de OEE e apontamentos | `relowisa_production` |
| `activity` | Auditoria, terminal e retenção | `relowisa_activity` |
| `assistant` | Rex | nenhum |
| `portal` | Início, abas, sobre, idioma, página de erro, visão dos bancos e consulta SQL | nenhum |

- **Caminho de uma requisição:** o gateway lê o cabeçalho de login, pergunta à identity o que os grupos podem fazer (resposta guardada 15 s), escolhe o serviço pelo caminho e repassa o pedido com o principal assinado (HMAC-SHA256 com `RELOWISA_INTERNAL_SECRET`, válido por 5 minutos). O serviço confere a assinatura antes das suas regras de acesso.
- **Proteções do gateway:** apaga os cabeçalhos internos e de login que chegam do navegador e responde 404 a `/internal/*`.
- **Falha fechada:** sem a identity, ninguém entra. Quando outro serviço para, só as telas dele ficam fora.
- **Dados:** cada serviço com dados tem o seu banco e cria as próprias tabelas; um serviço nunca lê as tabelas de outro e pede o que precisa pela API interna. A produção guarda uma cópia só de leitura das máquinas, dos materiais e da demanda mensal do planejamento (`ref_*`), atualizada em até 5 s; a demanda de cada ano continua na cópia quando o planejamento passa para outro ano. Os nomes das tabelas não se repetem, então todos os serviços também podem usar um banco só.
- **Camadas de cada serviço** (`services/<serviço>/<serviço>_service/`): `app.py` (monta o serviço), `api/` (rotas), `services/` (casos de uso), `domain/` (regras puras), `repositories/` (SQL das próprias tabelas), `readers/` (planilhas), `presenters/` (dados para as telas), `clients/` (chamadas a outros serviços), `views/` (templates) e `schema.py` (tabelas).
- **Biblioteca comum** (`shared/relowisa_shared/`): `db` (MySQL com a interface do sqlite3, pool e TLS), `security`, `http` (cliente interno assinado), `web` (moldura, estáticos, gráficos), `i18n`, `timekeeping`, `spreadsheets`, `events`, `privacy` e `parameters` (catálogo dos parâmetros do sistema).
- **Parâmetros do sistema:** a identity grava só os valores mudados (`app_settings`, chaves `admin.param.*`) e os entrega com a política de acesso; cada serviço lê pelo catálogo de `relowisa_shared.parameters`, que tem o tipo, a faixa e o padrão de cada parâmetro. Um valor ausente ou inválido vale o padrão.
- **Regras do código**, conferidas pelos testes: uma responsabilidade por módulo; nenhum estado compartilhado entre requisições em atributos de função, `global` ou contêineres de módulo; SQL só nas tabelas do próprio serviço; sem comentários no código.
- **Execução:** no managed web hosting platform os sete serviços rodam num processo gunicorn (1 worker, `RELOWISA_THREADS` threads, 8 por padrão), com as mesmas assinaturas e regras; no Docker Compose ou no Container Apps, um contêiner por serviço. Detalhes em `docs/tecnica/ARQUITETURA.md`.

## 28. Banco de dados MySQL

- **Servidor:** managed relational database – servidor flexível (MySQL 8.4), `utf8mb4` com ordenação `utf8mb4_0900_as_cs`.
- **Modos:** um banco por serviço (`relowisa_<ambiente>_<serviço>`, cada um com o seu usuário) ou um banco compartilhado por todos os serviços (`MYSQL_DATABASE` igual em todos), que é o modo do Web App.
- **Conexão:** `relowisa_shared.db` abre as conexões (pool, TLS conferido, fuso da sessão = fuso da planta padrão) e traduz o SQL dos serviços para o MySQL.
- **Esquema:** na subida, cada serviço cria as tabelas e colunas que faltam no seu banco.
- **Organização dos bancos:** `python -m tools.database_split --source <banco>` mostra o plano; `--apply` copia as tabelas de um banco único para os bancos dos serviços (`--replace` copia de novo por cima), e `--mode shared --apply` prepara o banco único para todos os serviços. O banco de origem nunca é alterado.
- **Backup:** backups automáticos e restauração a um ponto no tempo do cloud provider (*Backup and restore*); para uma cópia avulsa, `mysqldump --databases` de um computador liberado no firewall.
- **Rede:** o firewall libera só os IPs de saída do Web App (ou do ambiente do Container Apps) e os computadores autorizados; a alternativa mais fechada é a rede virtual com ponto de extremidade privado.
- O único arquivo SQLite que a plataforma abre é o mês do histórico de OEE enviado em Importações, apagado depois da leitura.

Passo a passo em `docs/tecnica/MYSQL.md`.

## 29. Instalação, execução e variáveis de ambiente

Com Docker (um contêiner por serviço e um MySQL 8.4 com um banco por serviço):

```bash
cp .env.example .env                  # troque as senhas e o RELOWISA_INTERNAL_SECRET
docker compose up -d --build --wait   # http://localhost:8000
```

Sem Docker (os sete serviços num processo, todos no banco de `MYSQL_DATABASE`):

```bash
pip install -r requirements.txt
MYSQL_HOST=127.0.0.1 MYSQL_DATABASE=demo_development MYSQL_USER=relo MYSQL_PASSWORD=relo MYSQL_SSL=0 python -m tools.dev_server   # http://127.0.0.1:8000
```

Dependências principais: `bottle`, `gunicorn`, `PyMySQL`, `certifi`, `cryptography`, `pandas`, `openpyxl` e `python-calamine`.

| Variável | Significado | Padrão |
|---|---|---|
| `MYSQL_HOST`, `MYSQL_PORT` | Servidor MySQL (obrigatório nos serviços com banco) | —, `3306` |
| `MYSQL_DATABASE` | Banco do serviço, ou o banco compartilhado | `relowisa` |
| `MYSQL_USER`, `MYSQL_PASSWORD` | Login no MySQL (no cloud provider, a senha pela referência do Key Vault) | — |
| `MYSQL_SSL`, `MYSQL_SSL_CA` | TLS (`1`; `0` só fora do cloud provider) e arquivo de CA próprio | `1` |
| `MYSQL_TIMEZONE` | Fuso da sessão, só quando o da planta padrão não pode ser lido | — |
| `RELOWISA_AUTH` | `azure`, `dev` ou `off` (seção 3) | `azure` no cloud provider, senão `off` |
| `RELOWISA_DEV_GROUPS` | Grupos do modo `dev`, separados por vírgula | — |
| `RELOWISA_GROUP_IDS` | `NOME=object id;...` dos grupos internos (identity) | — |
| `RELOWISA_TRUST_HEADER` | `1` no gateway atrás da autenticação integrada do Container Apps | — |
| `RELOWISA_INTERNAL_SECRET` | Segredo das assinaturas, igual em todos os contêineres (um processo gera o seu) | — |
| `RELOWISA_<SERVIÇO>_URL` | Endereço interno de cada serviço | `http://<serviço>:8000` |
| `RELOWISA_THREADS` | Threads do gunicorn | `8` |
| `RELOWISA_AUDIT_MONTHS` | Retenção do log de auditoria | `12` |
| `RELOWISA_POLICY_TTL`, `RELOWISA_MAPS_TTL` | Segundos de cache da política e dos mapas de departamento | `5`, `10` |
| `RELOWISA_WARMUP` | `0` desliga o preparo dos caches na subida | `1` |
| `RELOWISA_HOST`, `PORT`, `RELOWISA_DEBUG` | Servidor de desenvolvimento | `127.0.0.1`, `8000`, `0` |

A lista completa está em `docs/tecnica/DEPLOY.md`.

## 30. Implantação no cloud provider

- **Web App (App Service), um processo:** compacte o **conteúdo** da pasta do projeto (`wsgi.py`, `gunicorn.conf.py` e `requirements.txt` na raiz do zip, sem `node_modules`, `coverage` e `tests`) e publique pelo Deployment Center. Comando de inicialização: `gunicorn -c gunicorn.conf.py wsgi:app`. O `wsgi.py` da raiz monta os sete serviços num processo (`tools/web_app`) sobre o banco de `MYSQL_DATABASE`. Prepare o banco uma vez com `python -m tools.database_split --source <banco> --mode shared --apply`.
- **Container Apps, um contêiner por serviço:** cada serviço é uma imagem do mesmo `Dockerfile` (`--build-arg SERVICE=<serviço>`); o gateway com entrada externa e autenticação integrada, os outros com entrada interna na porta 8000, todos com o mesmo `RELOWISA_INTERNAL_SECRET`.
- **Ajustes recomendados:** HTTPS Only, TLS mínimo 1.2, autenticação exigida (tenant único), senha do banco no Key Vault, FTP e SCM Basic Auth desligados, firewall do MySQL sem IPs pessoais, alertas do Activity Log.
- **Ambientes:** publique primeiro no Web App de desenvolvimento, confira e depois publique no de produção.

Passo a passo, variáveis e como voltar a uma publicação anterior: `docs/tecnica/DEPLOY.md`.

## 31. Testes e qualidade

- **Backend:** `MYSQL_HOST=… MYSQL_USER=… MYSQL_PASSWORD=… python tests/run_tests.py`. Cada arquivo de teste roda no seu processo e no seu banco `relowisa_t_*`, apagado no fim; cobertura em `coverage/coverage.xml`, com mínimo de 75 %.
- **Integração:** os serviços sobem num processo atrás do gateway real (`tests/support/stack.py`), então cada pedido passa pelo mesmo roteamento, assinatura e acesso da produção.
- **Regras:** `tests/unit/test_code_rules.py` e `tests/unit/test_table_ownership.py`.
- **Frontend:** `npm ci && npm run coverage` (jsdom e c8, mínimo de 25 %).
- **CI:** `.github/workflows/ci.yml` (backend no MySQL 8.4, frontend, Ruff, Bandit, os sete serviços no Docker Compose e SonarCloud).

Detalhes em `docs/tecnica/QUALIDADE.md`.

## 32. Solução de problemas

| Sintoma | Causa e ação |
|---|---|
| "Sem acesso" | A pessoa não está em nenhum grupo reconhecido; confira o Object ID do grupo e saia em `/.auth/logout` |
| Grupo novo não dá acesso | Falta o Object ID em *Administração › Grupos*; veja *Grupos do AD sem vínculo* |
| Telas sem dados de um departamento | O grupo não tem o departamento, ou o registro está noutro departamento (seção 2) |
| BoM vazia | As cinco tabelas obrigatórias precisam estar carregadas |
| Material sem tamanho nominal | Sem roteiro, ou nem ele nem um ancestral tem tamanho válido na descrição |
| Demanda vazia num mês | Nenhum elemento de demanda na ERP_MD04 naquele mês |
| Material sem máquina na distribuição | Nenhuma máquina aceita o tamanho, a subcategoria ou tem dispositivo livre; o motivo aparece na linha |
| Serviço não sobe | Falta `MYSQL_HOST`, ou o firewall ou o TLS do MySQL recusam a conexão; veja o log do Web App |
| "Service unavailable" | O serviço da tela está parado; as outras telas continuam |
| Material fora do cálculo, da Programação ou da Linha do tempo | A regra de material acabado o deixa de fora; confira em *Administração › Material acabado › Verificar um material* |
| Painel de TV com *Sem conexão, tentando de novo* | A TV perdeu a rede ou o serviço de produção parou; os números ficam na tela e o painel volta sozinho |
| Painel de TV parado no login da Microsoft | A sessão venceu e o login pediu a conta; entre de novo no navegador da TV e responda **Sim** em *Continuar conectado?* |
| Parâmetro salvo e a tela igual | A mudança chega em poucos segundos; recarregue a página |
| *Nada foi salvo. Corrija os campos abaixo.* em Parâmetros do sistema | Um campo está fora da faixa ou contradiz outro da seção; corrija os campos marcados e salve de novo |
| Carrossel fora da lista ou *Carrossel não encontrado ou desligado.* | O carrossel não está *Ativo* em *Administração › Carrosséis de indicadores* |
| Slide com *Ainda não há dados de produção para este slide* | Não há folha de OEE nem histórico para a área, o período e os filtros do slide; os números aparecem sozinhos quando houver |

## 33. Documentação técnica

Em `docs/tecnica/`: requisitos e histórias de usuário (`REQUISITOS.md`), arquitetura com diagramas C4 (`ARQUITETURA.md`), implantação (`DEPLOY.md`), banco MySQL (`MYSQL.md`) e qualidade e testes (`QUALIDADE.md`).
