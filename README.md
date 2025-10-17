# CodeLeap DRF — Careers API (Secure Mode)

API em Django + DRF para o desafio CodeLeap. Implementa CRUD de posts em `/careers/`,
com **modo seguro** por padrão (criação/edição/deleção somente autenticado via sessão).
Inclui extras úteis: comentários, likes, throttling, paginação, Swagger, e endpoint de healthcheck.

## Stack
- Django 5, DRF 3.15
- Autenticação: sessão (cookie `sessionid`) — login em `/auth/login/`
- Documentação: `/api/docs/` (Swagger), `/api/redoc/`, `/schema/`
- Healthcheck: `/healthz/` (JSON)
- Padrões: Black, Ruff, Isort (via `pre-commit`)
- Pronto para Heroku: `Procfile`, `runtime.txt`, `settings_heroku.py` (Postgres, WhiteNoise)

## Endpoints principais
- `GET /careers/` — lista (pública). Filtros: `search=`, `ordering=`. Paginação: limit/offset.
- `POST /careers/` — cria post (*requer login*).
- `GET /careers/{id}/` — detalhe (público).
- `PATCH /careers/{id}/` — atualiza título/conteúdo (*somente dono*).
- `DELETE /careers/{id}/` — remove (*somente dono*).
- `POST /careers/{id}/like/` — toggle like (*autenticado*).
- `POST /careers/{id}/comments/` — cria comentário (*autenticado*).
- `GET|PATCH|DELETE /careers/{id}/comments/{seq}/` — gerência comentários (autores/dono do post).

## Setup local (dev)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# variáveis locais (exemplo)
cp .env.example .env

# migrações e superusuário
python manage.py migrate
python manage.py createsuperuser

# rodar testes
pytest

# rodar servidor
python manage.py runserver
```

> Para autenticar via navegador/Browsable API: acesse `/auth/register/` e crie um usuário,
> depois faça login em `/auth/login/`. No Swagger, escolha `cookieAuth`.

## Ambiente
- `DJANGO_SETTINGS_MODULE=codeleap_backend.settings` (dev) ou `codeleap_backend.settings_heroku` (prod)
- `SECRET_KEY` (obrigatória em prod)
- `ALLOWED_HOSTS` (ex.: `app.herokuapp.com`)
- `CSRF_TRUSTED_ORIGINS` (ex.: `https://app.herokuapp.com`)
- `DEBUG=0` em produção

## Notas
- Modo **seguro** é o padrão (liga permissões por usuário e auditoria).
- O repositório inclui `.gitignore` para não versionar `db.sqlite3`, `staticfiles/`, caches, etc.
- Healthcheck disponível em `/healthz/` (útil para probes/monitores).

## Próximos passos (quando solicitado)
Prepararei um guia com **comandos Git e Heroku** (criação do app, Postgres, variáveis de ambiente,
coleta de estáticos, smoke tests) para o deploy. Basta pedir.
