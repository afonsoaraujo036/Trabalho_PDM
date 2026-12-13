# AGENTS.md — Tastelume

Instruções para agentes de IA (e desenvolvedores) neste repositório. Trabalho académico de PDM: rede social de receitas.

## Início de cada sessão

1. Ler `.devin/context.md` — estado atual, decisões tomadas, o que falta.
2. Ver `README.md` (arranque e endereços) e `docs/testes.md` (estratégia de testes).
3. Ao concluir trabalho relevante, atualizar `.devin/context.md`.

## Stack

- **App:** Flutter/Dart em `mobile_app/` (não é Kotlin). MVVM com `provider` + `ChangeNotifier`.
- **Backend:** 4 microserviços FastAPI em `services/` (users 8001, recipe 8002, interaction 8003, activity 8004), cada um com PostgreSQL próprio, SQLAlchemy 2 e Alembic.
- **Integração:** `docker-compose.yml` (8 containers: 4 APIs + 4 BDs). O código está **na imagem** (não há bind-mount): alterações no backend exigem `docker compose build <serviço>`.

## Comandos

```bash
# Backend
docker compose up -d                       # arrancar
docker compose build recipe_service && docker compose up -d recipe_service   # após mudar código
docker compose stop                        # parar (preserva dados)
python3 scripts/seed.py                    # dados de demonstração (idempotente)

# Testes backend — venv local ignorada pelo git: .venv-test/
cd services/<serviço> && ../../.venv-test/bin/python -m pytest -q

# App
cd mobile_app
~/flutter/bin/flutter analyze              # deve dar 0 erros (avisos de depreciação do SDK são esperados)
~/flutter/bin/flutter test                 # 39 testes
~/flutter/bin/flutter build apk --debug
```

Ferramentas: Flutter em `~/flutter/bin/flutter`, ADB em `~/Android/Sdk/platform-tools/adb` (não estão no PATH).

## Telemóvel (Xiaomi/MIUI, id `2a5e9ac9`)

```bash
ADB=~/Android/Sdk/platform-tools/adb
for p in 8001 8002 8003 8004; do $ADB reverse tcp:$p tcp:$p; done   # perde-se ao desligar o cabo
$ADB push mobile_app/build/app/outputs/flutter-apk/app-debug.apk /sdcard/Download/tastelume.apk
```

- `adb install` falha (`INSTALL_FAILED_USER_RESTRICTED`, sem conta Mi): o utilizador instala manualmente a partir de `Download/`.
- Na app, o servidor é `127.0.0.1` (via `adb reverse`); o valor por omissão `10.0.2.2` é só para emulador.
- Cabo em modo «File transfer» e depuração USB ativa.

## Memória — IMPORTANTE

A máquina tem 7,6 GB e já crashou várias vezes (OOM) com Gradle + Docker + VS Code.

- Verificar `free -h` antes de builds. Só compilar o APK com **≥ 3 GB disponíveis**.
- Para compilar: `docker compose stop` e `pkill -f GradleDaemon` antes; voltar a arrancar o backend depois.
- Lançar o build destacado e ir verificando em intervalos curtos (esperas longas fazem a ferramenta desligar):
  `(setsid ~/flutter/bin/flutter build apk --debug > /tmp/apk.log 2>&1 < /dev/null &)` e depois `tail /tmp/apk.log`.
- Nunca correr builds, Docker e testes em paralelo.

## Regras

- **Segredos:** nunca ler, imprimir, alterar ou commitar `.env` (passwords das BDs, JWT, token interno).
- **Git:** não fazer commit nem push sem pedido explícito. Não alterar configuração do git. Remote `origin` = repositório do utilizador (`afonsoaraujo036/Trabalho_PDM`); `grupo` = original.
- **Dados:** não apagar volumes Docker nem bases de dados; nada de `git clean -fdx`.
- **Migrações:** colunas/tabelas novas exigem nova migração Alembic; nunca editar migrações aplicadas. Categorias novas vão para `services/recipe_service/app/categories.py` (semeadas no arranque, sem migração).
- **Âmbito:** manter o projeto simples. Ficaram de fora por decisão do utilizador: outbox/retries persistentes, modo offline, rascunhos, qualidade adaptativa de imagem, notificações de sistema/push.
- **Dependências:** não adicionar sem necessidade.
- **Documentação:** só registar resultados de testes realmente executados.
- **Revisão:** no fim de cada alteração, rever funcionalidade, arquitetura e segurança e dar um veredito (APROVADO / COM RESSALVAS / REJEITADO).
- Comunicação com o utilizador em **português de Portugal**.
