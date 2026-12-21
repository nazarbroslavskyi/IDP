# Helpdesk API

A support-ticket service built with FastAPI. Customers' tickets move through a status
workflow, agents comment on them, and tickets can be filtered and searched.

## Requirements

- [uv](https://docs.astral.sh/uv/) (installs Python 3.13 automatically)
- GNU Make (optional, every command below has a plain `uv run` equivalent)

## Setup

```bash
make install           # uv sync + pre-commit hooks
cp .env.example .env   # optional, defaults work
```

## Run

```bash
make dev               # http://127.0.0.1:8000, API docs at /docs
```

Data is kept in memory and resets on restart.

## Develop

```bash
make test              # pytest
make lint              # ruff check + format check
make format            # auto-fix and format
make typecheck         # pyright (strict)
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness check |
| POST | `/api/v1/tickets` | Create a ticket |
| GET | `/api/v1/tickets` | List tickets: `status`, `priority`, `assignee`, `tag`, `q`, `limit`, `offset` |
| GET | `/api/v1/tickets/{id}` | Get a ticket |
| PATCH | `/api/v1/tickets/{id}` | Update title, description, priority, assignee, tags |
| POST | `/api/v1/tickets/{id}/status` | Change status |
| DELETE | `/api/v1/tickets/{id}` | Delete a ticket and its comments |
| POST | `/api/v1/tickets/{id}/comments` | Add a comment |
| GET | `/api/v1/tickets/{id}/comments` | List comments |

Status workflow: `open → in_progress → waiting_on_customer / resolved → closed`.
A resolved ticket can be reopened; a closed one is final. Invalid changes return 409.

Errors share one format:

```json
{"error": {"code": "not_found", "message": "Ticket 7 not found", "details": []}}
```

## Structure

```
src/helpdesk/
├── main.py           # app setup
├── api/              # routes, dependency wiring, error handlers
├── services/         # business logic
├── repositories/     # storage interfaces + in-memory implementation
├── schemas/          # Pydantic request/response models
├── domain/           # dataclasses, enums, domain errors
└── core/             # config, logging, decorators
tests/
```

Requests flow `route → service → repository`. Services depend on repository
protocols, so the in-memory storage can be replaced by a database without changing them.
