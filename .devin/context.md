# Contexto do projeto — Tastelume

Última atualização: 2026-12-13.

## O que é

Trabalho académico de PDM (Programação de Dispositivos Móveis): app **Flutter** de rede social de receitas + 4 microserviços **FastAPI** com PostgreSQL, integrados por **Docker Compose**. Requisitos do enunciado: visitantes e registados, perfis, conteúdos categorizados, pesquisa, publicação com hardware (câmara), comentários, avaliações, favoritos, partilha, seguir, mensagens, notificações, dashboard; infraestrutura com serviços independentes, REST, containers e degradação graciosa.

## Arquitetura

| Serviço | Porta | Responsabilidade |
|---|---|---|
| users_service | 8001 | registo, login JWT, perfis, interesses, seguidores |
| recipe_service | 8002 | receitas, categorias, pesquisa, filtros, imagens, visualizações, «Para ti» |
| interaction_service | 8003 | comentários, gostos, avaliações, favoritos, partilhas, mensagens |
| activity_service | 8004 | eventos, notificações, estatísticas |

- Comunicação entre serviços por HTTP com `X-Internal-Token`, timeouts e circuit breakers.
- Eventos para o activity_service são **best-effort**: se o serviço estiver em baixo, estatísticas/notificações dessa ação perdem-se (limitação assumida; a outbox foi retirada).
- Swagger em `http://localhost:800X/docs` em cada serviço.

### App (`mobile_app/lib/`)

- `app.dart` — dependências, **tema global** (`_theme()`: verde-erva + lima + dourado, cards e campos arredondados) e `AuthGate`.
- `core/config.dart` — anfitrião do backend (guardado em `shared_preferences`).
- `services/backend.dart` — clientes das 4 APIs (`RecipeApi.list` aceita `category`, `difficulty`, `sort`, `personalized`, `q`, `ingredient`, `ids`).
- `viewmodels/` — um por ecrã (feed, search, favorites, profile, recipe_detail, stats, notifications, messages, auth, create_recipe).
- `views/navigation.dart` — `requireSession()` protege ações privadas (SnackBar com `persist: false` e 4 s).
- `views/home_shell.dart` — visitante: Início · Procurar · **Entrar** (sai para o login); registado: Início · Procurar · Avisos · Perfil.

## Funcionalidades e decisões

- **Visitante** (`AuthStatus.guest`): vê feed, pesquisa, perfis e detalhes; ações privadas pedem login.
- **«Para ti»**: com sessão, as receitas das categorias dos interesses aparecem primeiro; depois por popularidade (`views + 3·likes + 4·comentários + 2·nº avaliações × média`). Os interesses são escolhidos por chips de categoria em `edit_profile_screen.dart` e gravados como **nomes** de categoria (o backend compara nome e slug normalizados).
- **16 categorias**: 9 originais + portuguesa, italiana, asiática, mexicana, indiana, brasileira, mediterrânica.
- **Filtro de dificuldade** (`facil`/`media`/`dificil`) no backend (`GET /recipes?difficulty=`) e chips no feed.
- **Pesquisa**: «Receitas» procura só no título; «Só ingredientes» só nos ingredientes. Texto tratado como um único bloco (não suporta vários ingredientes).
- Pesquisa de utilizadores paginada (20 de cada vez, «Carregar mais»); favoritos carregados em blocos de 50 (sem limite).
- Partilhar uma receita cria também uma `DirectMessage` («Partilhou a receita «X».»), por isso a conversa aparece ao remetente e ao destinatário.
- «Nova conversa» e «Partilhar» abrem `UserSearchDialog` (em `views/common/widgets.dart`): pesquisa de utilizadores com resultados ao vivo (já não exige o nome exato).
- Dashboard «Atividade no período»: ações registadas no período (não totais atuais).
- Notificações só dentro da app (polling de 30 s); sem push.

## Estado verificado

- Backend: users 23, recipe 31, interaction 27, activity 24 testes — todos a passar (2026-12-13).
- Flutter: 39 testes a passar, `flutter analyze` com 0 erros.
- App instalada e usada no telemóvel físico: login, registo, visitante, feed, categorias, filtros, perfil e aviso de visitante validados pelo utilizador.
- Seed: 10 utilizadores, 41 receitas, todas as categorias com 2–4 receitas. Password das contas de demonstração: `Tastelume123`. O utilizador criou também a conta `JoaoCozinhas` (password redefinida para `Tastelume123`).
- `scripts/e2e_local.py` (19 verificações) não foi re-executado recentemente: falta `uvicorn` na `.venv-test` e havia pouca RAM.

## Git

- Branch `main`; o utilizador já fez commit das alterações até «fix no bug do aviso ao visitante» (`732cc32`).
- `README.md` foi revisto (contagens, funcionalidades, instruções USB/APK) e **ainda não foi commitado**; estes ficheiros de contexto também não.
- Nada foi enviado com push nesta fase sem pedido do utilizador.

## Pendente / ideias

- Validar no telemóvel: câmara ao publicar, comentários, avaliações, favoritos, partilha, mensagens, dashboard.
- Rever `docs/testes.md`, `docs/relatorio.md` e `docs/guiao-demo.md` para refletir o estado atual (contagens, categorias, filtros, interesses por categoria).
- Possível melhoria: pesquisa por vários ingredientes separados por vírgula (todas as condições).
- Antes de alterar migrações, confirmar `alembic_version` nas bases (só existem migrações `0001`).

## Histórico resumido

1. Auditoria do repositório face ao enunciado; validação do Docker Compose real.
2. Implementação extensa de extras opcionais (outbox, offline, rascunhos, notificações locais) → a máquina crashou repetidamente por falta de RAM → **revertido** para o commit `1468e34` a pedido do utilizador.
3. Reaplicado só o obrigatório: modo visitante e proteção das ações privadas; paginação de utilizadores; favoritos sem limite de 50; clarificação do dashboard.
4. Projeto Android gerado (INTERNET + cleartext no manifest); APK instalado no telemóvel.
5. Novo visual, 7 categorias novas, filtro de dificuldade, detalhe da receita redesenhado, interesses por categoria, mais dados de demonstração, botão «Entrar» para visitantes, correção do aviso que não desaparecia (`persist: false`).
