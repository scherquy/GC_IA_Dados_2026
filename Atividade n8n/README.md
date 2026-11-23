# Automação de Gastos Diários

Este projeto foi desenvolvido como parte da **atividade n8n**. O objetivo foi criar um fluxo de automação para resolver um problema real do meu dia a dia.

## O Problema
Eu utilizo uma planilha no Google Sheets para controlar meus gastos mensais. Porém, o processo de abrir a planilha, procurar a linha do dia atual e a coluna da categoria correta para digitar o valor era manual, demorado e muitas vezes eu esquecia de preencher.

## A Solução
Criei um fluxo de automação no n8n que conecta um formulário na minha planilha de gastos e ao meu e-mail.

O fluxo é dividido em dois caminhos:
1. **Registro Automático:** Quando preencho o formulário, o n8n lê a resposta, descobre qual é o dia e a categoria, e insere o valor automaticamente na célula exata da minha planilha mensal.
2. **Lembrete Diário:** Todos os dias às 21h, o n8n me envia um e-mail com o link do formulário, para garantir que eu não esqueça de registrar os gastos do dia.

## Tecnologias Utilizadas
* **n8n**
* **Google Forms**
* **Google Sheets**
* **Gmail**
* **Google Cloud (OAuth2)**

## Lógica de Funcionamento
* O nó **Respostas no Forms** monitora a planilha de respostas do formulário.
* O nó **Salvar Respostas na Planilha** busca a linha correspondente ao **Dia** e utiliza **expressões condicionais** (ex: `{{ $json['CATEGORIA'] === 'Mercado' ? $json['VALOR'] : '' }}`) para preencher apenas a coluna da categoria escolhida, mantendo os gráficos e somatórios da planilha intactos.
* O nó **Lembrete Diário** dispara o nó **E-mail com Lembrete** diariamente às 21h.