# BrunoDev — Atendente Inteligente no WhatsApp

FastAPI + Meta webhook + OpenAI gpt-4o-mini + MySQL na Azure.

## Arquitetura
- `main.py` FastAPI `GET/POST /webhook`, `GET /health`. Anti-duplicidade atomica via `mensagens_processadas`.
- `ai_service.py` gpt-4o-mini so classifica. Erro/sem credito/sem chave -> menu fixo (fallback).
- `database.py` MySQL Azure (PyMySQL, TLS). Tabelas em `schema_mysql.sql`.
- `conversation_service.py` fluxo BrunoDev: leads + servicos + agendamento.
- `agenda_service.py` horarios reais, sem inventar.
- `whatsapp_service.py` envio Meta.

## Banco MySQL Azure
- Server: `brunodev-atendente-mysql.mysql.database.azure.com` (Chile Central, Burstable B1s, 32 GiB, MySQL 8.0)
- Resource Group: `rg-brunodev` | Database: `brunodev_atendente`
- Tabelas: `clientes`, `servicos`, `leads` (nome, telefone, ramo, cidade, servico_interesse, status), `agendamentos`, `mensagens_processadas`, `conversas`
- Trava horario: coluna gerada `slot_ativo` UNIQUE so quando `status='ativo'` — cancelado libera.
- Conexao so no `.env`: `MYSQL_HOST/PORT/USER/PASSWORD/DATABASE`. Senha nunca no codigo/Git (`.env` no `.gitignore`).

## Conversa por camadas
Apresentação fixa com 4 opções. Cada opção abre um fluxo de uma pergunta por vez:
1 site (ramo, cidade, presença, objetivo, nome), 2 Atendente + IA (demonstração, ramo, cidade,
tipo de atendimento, dor, nome), 3 Meta Ads (destino, ramo, cidade, presença, investimento
até R$ 200, nome) e 4 falar com o Bruno (4 dias úteis gerados da data atual, período, assunto, nome).
Texto livre é interpretado localmente e pela OpenAI (extração estruturada); o Python valida,
decide o próximo passo e grava. Falha da OpenAI cai no menu fixo. `menu`, `voltar` e `início`
voltam à apresentação sem apagar o lead. Sem preço, prazo ou horário inventado.

## Comandos internos (só número do Bruno)
`LEADS`, `AGENDAMENTOS`, `CONVERSA CODIGO`, `RESUMO` e `CONFIRMAR CODIGO HH:MM`.
Outro número é tratado como cliente comum.

## Inatividade
`INATIVIDADE_SEGUNDOS` (padrão 60). Fluxo incompleto recebe uma única mensagem de
encerramento, a sessão pausa e o cliente pode continuar de onde parou. Fluxo concluído
não recebe encerramento.

## Migração e como voltar atrás
`init_db` cria `agendamentos_conversa` e `historico_mensagens` e adiciona colunas novas
em `leads` e `conversas` somente se não existirem. Nada é apagado. Reversão no fim de
[schema_mysql.sql](schema_mysql.sql). O painel futuro pode ler `leads`,
`agendamentos_conversa`, `conversas` e `historico_mensagens`.

## Rodar
```bash
cd /home/brunodev/VIKINGS_PYTHON/CHATBOT/assistente_bruno
/home/brunodev/VIKINGS_PYTHON/CHATBOT/.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8001
# outro terminal
npx --yes localtunnel --port 8001
```
Webhook Meta: `https://SUA-URL.loca.lt/webhook` verify `teste`.

## Custo / credito estudante
Azure for Students = US$ 100. Este MySQL B1s+32GiB custa ~US$ 16-19/mes = 16-19% do credito/mes (~5-6 meses so ele).
Atencao: ja existe outro MySQL `python` (B1ms, projetonuvem) consumindo tambem. Monitore em Azure > Cost Management. Firewall `AllowAllDevTemp` aberto para dev — restrinja para seu IP depois.
