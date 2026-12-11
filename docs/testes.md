# Testes

## Estado após simplificação para os requisitos obrigatórios

O código foi restaurado ao commit `1468e34` publicado em `Trabalho_PDM`, reaplicando acesso visitante e proteção das ações privadas. Foram também corrigidos a paginação de utilizadores (botão para carregar páginas de 20), o carregamento de todas as receitas de favoritos (pedidos sequenciais de até 50 IDs) e a explicação do dashboard como atividade registada no período, não totais atuais.

Foram adicionados testes de sessão visitante, bloqueio de mensagens sem login e `pagination_viewmodels_test.dart`: páginas adicionais de utilizadores, duplicados, repetição após falha, respostas atrasadas, favoritos com 0/50/51/101 receitas e receitas apagadas. **Ainda não foram executados nesta versão.** As contagens e validações abaixo descrevem a base anterior, não uma nova execução após estas alterações.

Não foram executados builds, analyzer ou testes após a restauração para evitar nova pressão de RAM. A validação no telefone continua pendente. As notificações mantidas são as existentes dentro da app, sem push ou notificações locais de sistema. Offline, rascunhos, adaptação de imagem e outbox não fazem parte desta versão.

Os containers foram parados, sem apagar volumes. Antes do próximo arranque, verificar se as bases existentes receberam migrações `0002_*` durante a versão entretanto retirada: não apagar dados nem reverter migrações automaticamente.

## Backend (pytest, SQLite em memória) — 104 testes

```powershell
# Windows
cd services\users_service        # idem recipe_service, interaction_service, activity_service
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest -q
```

```bash
# Linux / macOS
cd services/users_service        # idem recipe_service, interaction_service, activity_service
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
```

| Serviço | Testes |
|---|---|
| Users | 23 |
| Recipe | 30 |
| Interaction | 27 |
| Activity | 24 |

## Ponta-a-ponta sem Docker — 19 verificações

`scripts/e2e_local.py` arranca os 4 serviços reais (uvicorn + migrações Alembic em SQLite temporário), corre `scripts/seed.py` **duas vezes** (idempotência) e verifica:

- dados semeados (13 receitas com imagem, 5 utilizadores, sem duplicados) e contadores propagados entre serviços;
- notificações, contador de não lidas, marcar como lidas, estatísticas e top de receitas;
- feed personalizado;
- **degradação graciosa**, desligando serviços a meio: sem Activity Service (comentar e ver receitas continuam), sem Users Service (feed, detalhe e criar receita continuam; enviar mensagem devolve 503 e não grava nada) e sem Recipe Service (resumo de interações e gostos nunca devolvem 500).

```bash
# Linux / macOS (em Windows usa-se os mesmos comandos com caminhos \)
pip install -r services/users_service/requirements-dev.txt
pip install -r services/recipe_service/requirements.txt
python scripts/e2e_local.py
```

## Flutter

`mobile_app/test/` — formatação e datas (UTC), modelos JSON, `ApiClient` (token, 401, 422 traduzido, 503/rede) e `AuthViewModel` (sessão recuperada, offline, token expirado, login). Executar: `flutter test`.

## Docker Compose (PostgreSQL real) — validado em 09/12/2026

`docker compose up --build` executado com sucesso: os 8 containers (4 serviços + 4 bases) ficam `healthy` e cada serviço aplica as migrações Alembic ao arrancar. Verificado manualmente contra a stack em execução:

- `/health` → 200 nos 4 serviços; `/categories` e `/recipes` públicos;
- `scripts/seed.py` → 5 utilizadores, 13 receitas, gostos/avaliações/comentários, favoritos, partilhas e mensagens;
- login (`identifier` + `password`) → JWT; interações (`like_count`, `comment_count`, distribuição de ratings), notificações (`unread`), `stats/me` (totais);
- **degradação graciosa**: `docker compose stop interaction_service` → detalhe e lista de receitas continuam 200; `docker compose stop users_service` → login falha (esperado), receitas públicas continuam 200; `start` recupera ambos sem intervenção.

## O que ainda tem de ser validado por ti

- Compilação e execução da app Flutter num emulador/telemóvel (`flutter analyze`, `flutter run`), incluindo a câmara.
