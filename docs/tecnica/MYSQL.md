# RELOWISA no managed relational database: passo a passo

O RELOWISA guarda todos os dados no servidor MySQL **db.example.internal** (managed relational database, servidor flexível, MySQL 8.4, Brazil South). O gateway, o assistente e o portal não abrem banco. Não existe banco em arquivo: sem `MYSQL_HOST` os serviços com dados não sobem, também nos testes automáticos e no desenvolvimento local, que usam um servidor MySQL próprio. O único .db que a plataforma lê é o arquivo do mês do histórico de OEE carregado em Importações (serviço Produção): ele é lido, os dados vão para o MySQL e o arquivo é apagado.

Há dois modos:

- **Compartilhado** (managed web hosting platform): todos os serviços no banco do ambiente (`demo_production` ou `demo_development`), com o usuário do Web App. Os nomes das tabelas não se repetem entre os serviços, e cada serviço continua tocando só nas próprias tabelas.
- **Um banco por serviço** (contêineres): cada serviço com dados tem **o seu banco e o seu usuário** e só ele lê e grava ali.

| Serviço | Banco e usuário no prd | Banco e usuário no dev | Tabelas |
|---|---|---|---|
| identity | `demo_production_identity` | `demo_development_identity` | 11 (grupos, permissões, plantas, departamentos, famílias, controladores MRP, configurações, códigos do AD sem vínculo) |
| planning | `demo_production_planning` | `demo_development_planning` | 52 (dados mestres, ERP, BoM, kanban, sequenciamento, notas e caixas virtuais) |
| production | `demo_production_production` | `demo_development_production` | 16 (OEE, metas, áreas, apontamentos) |
| activity | `demo_production_activity` | `demo_development_activity` | 2 (auditoria e log de execução, sem dados pessoais) |

A lista completa das tabelas de cada banco está na [arquitetura](ARQUITETURA.md), seção 7.

Documentos relacionados: [Deploy](DEPLOY.md) · [Arquitetura](ARQUITETURA.md)

## 1. Firewall

Em **Settings › Networking** do servidor ficam liberados só:

- os *Outbound IP addresses* do Web App (modo compartilhado), ou o IP público do NAT Gateway da sub-rede do ambiente do Container Apps ([DEPLOY.md](DEPLOY.md), seção 5.2);
- o IP de um computador autorizado, só enquanto for necessário (crie a regra, faça o trabalho e apague a regra).

A opção mais fechada é o **acesso privado**: o aplicativo e o servidor na mesma rede virtual, com ponto de extremidade privado, no lugar das regras com IP público.

## 2. Criar os bancos e os usuários

Conecte no servidor de um computador liberado no firewall, com o MySQL Workbench, o DBeaver ou o cliente `mysql`:

- Host: `db.example.internal.mysql.database.azure.com`, porta `3306`
- Usuário: o administrador do servidor e a senha dele
- SSL: **obrigatório** (no Workbench: aba *SSL*, "Use SSL: Require")

**Modo compartilhado** (Web App), um banco e um usuário por ambiente:

```sql
CREATE DATABASE demo_production CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE USER '<usuário-do-web-app>'@'%' IDENTIFIED BY '<senha>';
GRANT ALL PRIVILEGES ON demo_production.* TO '<usuário-do-web-app>'@'%';
FLUSH PRIVILEGES;
```

Depois, prepare o banco com `python -m tools.database_split --source demo_production --mode shared --apply` (seção 4).

**Um banco por serviço** (contêineres). Troque as quatro senhas por senhas longas e diferentes; para o dev, o mesmo script com `dev` no lugar de `prd`:

```sql
CREATE DATABASE demo_production_identity   CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE DATABASE demo_production_planning   CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE DATABASE demo_production_production CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;
CREATE DATABASE demo_production_activity   CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_as_cs;

CREATE USER 'demo_production_identity'@'%'   IDENTIFIED BY '<senha-identity>';
CREATE USER 'demo_production_planning'@'%'   IDENTIFIED BY '<senha-planning>';
CREATE USER 'demo_production_production'@'%' IDENTIFIED BY '<senha-production>';
CREATE USER 'demo_production_activity'@'%'   IDENTIFIED BY '<senha-activity>';

GRANT ALL PRIVILEGES ON demo_production_identity.*   TO 'demo_production_identity'@'%';
GRANT ALL PRIVILEGES ON demo_production_planning.*   TO 'demo_production_planning'@'%';
GRANT ALL PRIVILEGES ON demo_production_production.* TO 'demo_production_production'@'%';
GRANT ALL PRIVILEGES ON demo_production_activity.*   TO 'demo_production_activity'@'%';
FLUSH PRIVILEGES;
```

Cada usuário só enxerga o banco do seu serviço, então um serviço não consegue ler as tabelas de outro nem por engano. O usuário administrador não é usado pelos serviços. Conferência: `SHOW GRANTS FOR 'demo_production_planning'@'%';` mostra só `demo_production_planning.*`.

No Docker Compose local o script é o `deploy/mysql/init.sql`: cria os bancos `relowisa_identity`, `relowisa_planning`, `relowisa_production` e `relowisa_activity` para um usuário `relowisa`.

## 3. Variáveis

**Web App:** `MYSQL_HOST`, `MYSQL_DATABASE` (`demo_production` ou `demo_development`), `MYSQL_USER` e `MYSQL_PASSWORD` como referência do Key Vault, `@Microsoft.KeyVault(VaultName=<cofre>;SecretName=mysql-password-<ambiente>)`, com a identidade gerenciada do Web App no papel **Key Vault Secrets User** ([DEPLOY.md](DEPLOY.md), seção 4.1).

**Container Apps** (**Containers › Environment variables**, ou `--env-vars` no `az containerapp create`), com a senha guardada como segredo do app (`secretref:`), de preferência ligado a um segredo do Key Vault:

| Serviço | `MYSQL_DATABASE` | `MYSQL_USER` | `MYSQL_PASSWORD` |
|---|---|---|---|
| relowisa-identity | `demo_production_identity` | `demo_production_identity` | `secretref:mysql-password` com `<senha-identity>` |
| relowisa-planning | `demo_production_planning` | `demo_production_planning` | `secretref:mysql-password` com `<senha-planning>` |
| relowisa-production | `demo_production_production` | `demo_production_production` | `secretref:mysql-password` com `<senha-production>` |
| relowisa-activity | `demo_production_activity` | `demo_production_activity` | `secretref:mysql-password` com `<senha-activity>` |

Em todos: `MYSQL_HOST=db.example.internal.mysql.database.azure.com`.

Opcionais:

| Nome | Para quê | Padrão |
|---|---|---|
| `MYSQL_PORT` | Outra porta | `3306` |
| `MYSQL_SSL_CA` | Caminho de um certificado de CA próprio | os certificados do sistema (o servidor da cloud provider usa a DigiCert Global Root G2, que já está na imagem) |
| `MYSQL_TIMEZONE` | Fuso das datas gravadas, ex. `-03:00`, só quando o fuso da planta padrão não pode ser lido; o fuso da sessão é o da planta padrão (*Administração › Configurações › Data e hora*), atualizado sem reiniciar | o fuso do processo |
| `MYSQL_POOL_SIZE` | Conexões guardadas por processo | `12` |

Com o padrão, um processo usa no máximo 12 conexões; em contêineres, cada ambiente usa no máximo 48 (4 serviços × 12). Confira se o `max_connections` do servidor (**Server parameters**) passa da soma dos ambientes.

**TLS.** A conexão sempre usa TLS com verificação do certificado e do nome do servidor, e cada conexão nova confere na própria sessão (`SHOW SESSION STATUS LIKE 'Ssl_version'`) que o TLS está ligado: sem TLS, a conexão é fechada sem ser usada e o erro vai para o log. No cloud provider `MYSQL_SSL=0` é ignorado. Deixe `require_secure_transport` em **ON** e `tls_version` com TLSv1.2 e TLSv1.3 no servidor (*Settings › Server parameters*), para que o próprio servidor também recuse um cliente sem TLS. No cloud provider, faltando `MYSQL_DATABASE`, `MYSQL_USER` ou `MYSQL_PASSWORD`, o serviço não sobe e o log diz qual falta.

## 4. Ferramenta de bancos (`tools.database_split`)

`python -m tools.database_split` organiza os bancos dentro do próprio servidor MySQL, sem baixar nada, e **nunca altera o banco de origem**.

| Opção | Padrão | Para quê |
|---|---|---|
| `--source` | `MYSQL_DATABASE` | Banco de origem |
| `--mode split` | `split` | Copia as tabelas do banco de origem para um banco novo por serviço |
| `--mode shared` | | Prepara o banco de origem para todos os serviços (modo compartilhado) |
| `--prefix` | o nome do banco de origem | Os bancos novos se chamam `<prefixo>_<serviço>` |
| `--apply` | desligado | Faz a mudança; sem ele só mostra o plano e termina com "Nothing was changed" |
| `--replace` | desligado | Copia de novo por cima de bancos novos que já existem |

- **split:** cria cada banco `<prefixo>_<serviço>` que falta, cria as tabelas de cada serviço com o mesmo `schema.ensure` da subida e copia cada tabela com `INSERT ... SELECT`, só com as colunas que existem nos dois lados. As configurações `admin.*` vão para `app_settings` (identity) e as outras para `planning_settings` (planning); o registro de importações da Produção vai para `production_import_log`. O usuário precisa ler a origem e criar os bancos novos (o administrador do servidor).
- **shared:** cria no banco de origem as tabelas de controle de cada serviço que faltam e copia para elas as configurações do planejamento e as últimas cargas da Produção com `INSERT IGNORE`, então rodar de novo não duplica nada. Basta o usuário do Web App.
- Código de saída: `0` terminou, `1` recusou (bancos novos já existem e faltou `--replace`), `2` problema de configuração (sem as variáveis `MYSQL_*` ou banco de origem inexistente).
- `tests/integration/test_database_split.py` confere o plano sem `--apply`, a cópia e o filtro de cada tabela, a recusa sem `--replace`, o modo compartilhado rodando duas vezes e a origem inexistente.

## 5. Conferir

- **Administração › Banco de dados** (`/database`): um quadro por banco com o servidor, o banco, o tamanho e as tabelas com o número de linhas.
- No mesmo lugar, o quadro **Criptografia**: HTTPS na conexão do navegador, a versão do TLS e a cifra da conexão com o MySQL com "certificado do servidor conferido", **Sim** em "O servidor MySQL exige TLS" (`require_secure_transport = ON`) e os dados armazenados.
- `/health` responde `ok`.
- Abra Programação, Cálculos e Folhas de OEE e confira alguns números conhecidos.

## 6. Backup e restauração

O servidor flexível faz backup automático (7 dias por padrão; até 35 em **Settings › Backup and restore**). A restauração a um ponto no tempo cria um servidor novo com **todos os bancos no mesmo instante**, então os dados dos serviços continuam coerentes entre si; depois troque o `MYSQL_HOST`. Para uma cópia em arquivo, use o `mysqldump` de um computador liberado no firewall, com todos os bancos no mesmo comando:

```bash
mysqldump --single-transaction --ssl-mode=REQUIRED -h db.example.internal.mysql.database.azure.com -u <administrador> -p \
  --databases demo_production > demo_production.sql
```

Em contêineres, liste os quatro bancos `demo_production_<serviço>` no `--databases`.

## 7. Observações

- Coloque o ambiente do dev no **Brazil South**, como o servidor, para que as consultas não atravessem o continente.
- **Dados armazenados:** o servidor cifra no disco os arquivos de dados, os backups e os logs com AES-256 (chaves gerenciadas pela Microsoft), sempre ligado; o RELOWISA não cifra campos por conta própria ([Arquitetura](ARQUITETURA.md), D28). Chaves próprias (*customer-managed keys*, no Key Vault), se exigidas, são configuradas no servidor, não no RELOWISA.
- **Senhas:** guarde-as no Key Vault e troque-as periodicamente (nova versão do segredo, `ALTER USER ... IDENTIFIED BY` no servidor e reinício do aplicativo).
- Os testes automáticos rodam contra um MySQL 8.4 (`python tests/run_tests.py`, um banco `relowisa_t_*` por arquivo de teste, apagado no fim, no modo compartilhado). Ver [QUALIDADE.md](QUALIDADE.md).

## Como funciona por dentro

A biblioteca `relowisa_shared.db`, usada por todos os serviços com banco, oferece a interface do `sqlite3` (conexão, cursor, `Row`, `executescript`, `lastrowid`) por cima do PyMySQL e traduz o SQL para o MySQL na hora (`sql_translator.py`, `ddl_translator.py`): `?` para `%s`, `datetime('now','localtime')`, `INSERT OR REPLACE`, `ON CONFLICT ... DO UPDATE`, `GROUP_CONCAT`, `COLLATE NOCASE`, `PRAGMA table_info` (respondido pelo `information_schema`, `catalog.py`), `CREATE TABLE` (tipos, `AUTO_INCREMENT`, chaves de texto como `VARCHAR`) e outros. A tradução de cada comando fica guardada. As conexões ficam num pool por processo (`pool.py`) e reconectam sozinhas quando o servidor fecha uma conexão parada (`recovery.py`); ao abrir cada uma, `ConnectionPool.open_raw` confere o `Ssl_version` quando o TLS é exigido (`config.tls_wanted`), e `server.tls_status` alimenta o quadro Criptografia. Os erros do MySQL viram os erros equivalentes do `sqlite3` (`errors.py`; por exemplo, chave duplicada vira `IntegrityError`).

Cada serviço recebe um objeto `Database` na raiz de composição e abre as transações com ele: `reading()` (leitura), `writing()` (grava no fim, desfaz se der erro) e `readonly()` (transação só de leitura, usada pelo console SQL).

**Caches e carimbos de mudança.** `Database.stamp(tables=(...))` devolve um valor que muda quando uma daquelas tabelas é gravada: os commits deste processo por tabela mais o `update_time` do `information_schema.tables` (gravações de outros processos, lido no máximo a cada 2 s). `Database.memo(nome, tabelas, calcular)` guarda um valor até uma das tabelas mudar. Um `UPDATE` ou `DELETE` que não muda nenhuma linha, um `CREATE TABLE IF NOT EXISTS` e a criação de índices não contam. O Planejamento prepara os caches grandes em segundo plano ao subir e depois de cada importação (`services/warmup.py`).
