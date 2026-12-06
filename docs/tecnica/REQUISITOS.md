# Requisitos demonstrativos

Este documento descreve um cenário fictício de demonstração. Nomes, cadastros, limites e exemplos não representam uma operação real.

## Escopo

Aplicação web modular para organizar solicitações, distribuir itens entre estações de trabalho, acompanhar etapas e apresentar indicadores operacionais. O projeto utiliza serviços independentes, autenticação configurável e banco de dados relacional.

## Regras de negócio fictícias

1. Cada item de demonstração pertence a uma categoria genérica.
2. Cada estação pode processar até 25 unidades por ciclo, como valor ilustrativo.
3. A prioridade é calculada a partir de uma pontuação fictícia: prioridade base (1–5) multiplicada pela quantidade solicitada.
4. Itens com pontuação igual são ordenados pelo identificador alfanumérico.
5. Os painéis exibem somente dados sintéticos incluídos no ambiente de demonstração.
6. Indicadores de eficiência usam valores simulados e não devem ser interpretados como métricas reais.
7. Os grupos de acesso usam identificadores `DEMO_*`, sem relação com diretórios corporativos.
8. As categorias, limites e exemplos podem ser alterados livremente para fins de teste.

## Segurança e privacidade

- Não incluir dados pessoais, nomes de clientes, códigos internos, endereços de servidores ou identificadores de ambientes reais.
- Utilizar credenciais fictícias exclusivamente em desenvolvimento.
- Armazenar segredos reais fora do repositório.
- Restringir o acesso por função e validar permissões no servidor.
- Manter registros técnicos sem dados pessoais ou segredos.

## Observação

Os exemplos deste documento são placeholders educacionais. A lógica e os dados de produção devem ser definidos separadamente pelo proprietário do sistema.
