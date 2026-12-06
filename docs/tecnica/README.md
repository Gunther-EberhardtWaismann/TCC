# Documentação técnica do RELOWISA

O RELOWISA é formado por sete microsserviços em Python (gateway, identity, planning, production, activity, assistant e portal) atrás de um gateway, com os dados no managed relational database e o login pelo Example Identity Provider. No cloud provider App Service os sete rodam num processo só, num banco compartilhado; no container hosting platform cada serviço tem o próprio contêiner e, se quiser, o próprio banco.

A plataforma segue a hierarquia Planta › Departamento › Família › Área › Máquina, tudo cadastrado na tela. O acesso vem só dos grupos do directory service e nenhum dado pessoal é guardado. Todas as conexões são cifradas (HTTPS no navegador e TLS com o MySQL) e os dados guardados ficam cifrados pelo cloud provider.

| Documento | Conteúdo |
|---|---|
| [REQUISITOS.md](REQUISITOS.md) | Atores, requisitos funcionais e não funcionais, user stories com critérios de aceitação, casos de uso e próximos passos de infraestrutura |
| [ARQUITETURA.md](ARQUITETURA.md) | Catálogo dos sete serviços, diagramas C4 (contexto, contêineres, componentes), roteamento, assinatura entre os serviços, API interna, caches, falhas, dados por serviço, regras do código, sequências, implantação, decisões, privacidade e departamentos |
| [DEPLOY.md](DEPLOY.md) | gunicorn, ambiente local (Docker Compose e servidor de desenvolvimento), managed web hosting platform passo a passo (Key Vault, login, publicação), container hosting platform, variáveis de ambiente e CI |
| [MYSQL.md](MYSQL.md) | managed relational database: modo compartilhado e um banco por serviço, firewall, criação dos bancos, configurações, TLS, a ferramenta `tools.database_split` e backup |
| [QUALIDADE.md](QUALIDADE.md) | Estratégia de testes, como rodar, cobertura por serviço, regras do código conferidas por testes, Ruff, Bandit, SonarCloud e CI |

As imagens dos diagramas ficam em [img/](img/). O manual do usuário fica em [../DOCUMENTACAO.pt.md](../DOCUMENTACAO.pt.md) (também em [inglês](../DOCUMENTATION.en.md), [espanhol](../DOCUMENTACION.es.md) e [alemão](../DOKUMENTATION.de.md)); a seção 27 do manual resume a arquitetura de microsserviços e o gateway.
