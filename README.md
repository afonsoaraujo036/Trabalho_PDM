# Tastelume

Rede social de receitas culinárias — trabalho académico de desenvolvimento de aplicações móveis.
Flutter (MVVM + Provider) + 4 microserviços FastAPI, cada um com a sua base de dados PostgreSQL, orquestrados com Docker Compose.

## Funcionalidades principais

- **Visitantes** veem o feed, pesquisam receitas e utilizadores e abrem perfis; ações privadas pedem login e o separador «Entrar» volta ao ecrã de entrada.
- **Registados** publicam receitas com fotografia (câmara ou galeria), comentam, dão gosto, avaliam (1–5), guardam em listas de favoritos, partilham, seguem e trocam mensagens.
- **16 categorias**, incluindo cozinhas do mundo (Portuguesa, Italiana, Asiática, Mexicana, Indiana, Brasileira, Mediterrânica).
- **Feed** ordenável (populares, recentes, melhor avaliadas, mais vistas) e filtrável por categoria e **dificuldade**.
- **«Para ti»**: os interesses do perfil são escolhidos entre as categorias e essas receitas aparecem primeiro.
- **Pesquisa** por texto (título, descrição e ingredientes) ou só por ingrediente.
- **Avisos** dentro da app e **dashboard** com a atividade das tuas receitas no período escolhido.

## Estado

| Componente | Estado |
|---|---|
| **Users Service** (registo, login JWT, perfis, interesses, seguidores) | ✅ 23 testes |
| **Recipe Service** (CRUD, categorias, pesquisa, filtros, imagens, visualizações, personalização) | ✅ 31 testes |
| **Interaction Service** (comentários, gostos, avaliações, favoritos, partilhas, mensagens) | ✅ 27 testes |
| **Activity Service** (eventos, notificações, estatísticas) | ✅ 24 testes |
| **App Flutter** (`mobile_app/`) | ✅ 39 testes, `flutter analyze` sem erros; APK instalado e usado num telemóvel Android físico |
| **Seed de dados** (`scripts/seed.py`) | ✅ Idempotente, só biblioteca padrão do Python: 10 utilizadores, 41 receitas |
| **Teste ponta-a-ponta** (`scripts/e2e_local.py`) | ✅ 19 verificações, incluindo desligar serviços |
| **Docker Compose** | ✅ 8 containers healthy com PostgreSQL reais |
| Relatório e guião do vídeo | 📝 Rascunhos em `docs/` |

## Arrancar tudo

**1) Backend**

```bash
cp .env.example .env              # Windows: copy .env.example .env
docker compose up --build -d
```

**2) Dados de demonstração** (na raiz do projeto, com o backend a correr)

```bash
python3 scripts/seed.py           # Windows: python scripts\seed.py
```

Contas: `ana_cozinha`, `rui_chef`, `marta_veg`, `joao_doces`, `sofia_mar`, `luca_pasta`, `mei_wok`, `carla_brasil`, `pedro_grelha`, `ines_fit` — password **`Tastelume123`**.

**3) App** — o projeto Android já está incluído (permissão de Internet e HTTP em desenvolvimento configurados)

```bash
cd mobile_app
flutter pub get
flutter run                       # emulador ou telemóvel ligado por USB
```

Para iOS, gerar a pasta uma vez com `flutter create --platforms=ios .` (ou `.\setup_platforms.ps1` no Windows, que também configura as permissões da câmara).

| Serviço | Porta | Swagger |
|---|---|---|
| Users | 8001 | http://localhost:8001/docs |
| Recipe | 8002 | http://localhost:8002/docs |
| Interaction | 8003 | http://localhost:8003/docs |
| Activity | 8004 | http://localhost:8004/docs |

Cada serviço aplica as suas migrações (`alembic upgrade head`) ao arrancar; o Recipe Service cria também as categorias em falta.

## Endereço do backend na app

Configurável no ecrã de login (ícone de servidor) ou com `--dart-define=API_HOST=...`.

| Dispositivo | Endereço |
|---|---|
| Emulador Android | `10.0.2.2` (valor por omissão) |
| Simulador iOS | `localhost` |
| Telemóvel por USB | `127.0.0.1`, depois de encaminhar as portas (ver abaixo) |
| Telemóvel na mesma rede Wi-Fi | IP do computador |

**Telemóvel Android por USB**

```bash
adb reverse tcp:8001 tcp:8001
adb reverse tcp:8002 tcp:8002
adb reverse tcp:8003 tcp:8003
adb reverse tcp:8004 tcp:8004
```

O encaminhamento perde-se ao desligar o cabo. Se o telemóvel bloquear a instalação por USB (p. ex. MIUI sem conta Mi), instalar o APK manualmente:

```bash
flutter build apk --debug
adb push build/app/outputs/flutter-apk/app-debug.apk /sdcard/Download/tastelume.apk
# no telemóvel: Ficheiros → Download → tastelume.apk
```

## Testes

Ver [docs/testes.md](docs/testes.md). Resumo: `python -m pytest -q` em cada pasta de `services/`; `python scripts/e2e_local.py` (sem Docker); `flutter test` em `mobile_app/`.

## Estrutura

```
tastelume/
├── mobile_app/                 # Flutter (MVVM + Provider), inclui android/
├── services/
│   ├── users_service/
│   ├── recipe_service/
│   ├── interaction_service/
│   └── activity_service/
├── scripts/
│   ├── seed.py                 # dados de demonstração
│   └── e2e_local.py            # teste ponta-a-ponta sem Docker
├── docs/
│   ├── architecture.md
│   ├── testes.md
│   ├── guiao-demo.md
│   └── relatorio.md
├── docker-compose.yml
└── .env.example
```
