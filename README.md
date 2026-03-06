# RPG Adventures API

API em FastAPI com arquitetura hexagonal para:

- cadastro/autenticação de usuário via Discord
- cadastro de personagens
- criação/finalização de aventuras por mestres (GM)
- espólio obrigatório (ouro e XP por personagem)
- relatório obrigatório por aventura
- compra e coleção de itens por personagem

## Executar localmente

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
uvicorn src.main:app --reload
```

## Variáveis de ambiente (Discord OAuth2)

- `DISCORD_CLIENT_ID`
- `DISCORD_CLIENT_SECRET`
- `DISCORD_REDIRECT_URI` (ex.: `http://127.0.0.1:8000/auth/discord/callback`)
- `OAUTH_STATE_SECRET` (chave aleatória para assinar `state`)

Swagger: `http://127.0.0.1:8000/docs`

## Endpoints MVP

- `GET /auth/discord/login`
- `GET /auth/discord/login/redirect`
- `GET /auth/discord/callback`
- `POST /characters`
- `GET /characters/{character_id}`
- `GET /characters/{character_id}/items`
- `POST /characters/{character_id}/items/purchase`
- `POST /items`
- `POST /adventures`
- `POST /adventures/{adventure_id}/participants`
- `POST /adventures/{adventure_id}/finish`
