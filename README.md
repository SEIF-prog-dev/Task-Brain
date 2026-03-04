# TaskBrain Backend

FastAPI + MongoDB (Motor) — ClickUp-inspired project management platform.

## Architecture

```
Pattern:       Repository → Service → Endpoint
Python 3.11
API version:   /api/v1/...
Auth:          JWT (access + refresh) + bcrypt
RBAC:          4 roles per workspace (OWNER, ADMIN, MEMBER, GUEST)
Realtime:      WebSocket per workspace
Soft delete:   All collections use is_deleted flag
Multi-tenant:  All routes under /workspaces/{workspace_id}/...
Pagination:    Page-based (page, page_size, total, total_pages)
```

## Data Hierarchy

```
User (global, cross-workspace)
 └── Workspace (tenant, has slug)
      └── Space (department/team container)
           └── List (has its own statuses: TODO, DOING, DONE...)
                └── Task (status, priority, assignees[], tags, due_date)
                     ├── Subtask (via parent_task_id)
                     └── Comment (with @mentions validation)
```

## RBAC (per workspace)

| Action              | OWNER | ADMIN | MEMBER | GUEST |
|---------------------|:-----:|:-----:|:------:|:-----:|
| Delete workspace    | ✅    | ❌    | ❌     | ❌    |
| Update workspace    | ✅    | ✅    | ❌     | ❌    |
| Manage members      | ✅    | ✅    | ❌     | ❌    |
| Update member roles | ✅    | ❌    | ❌     | ❌    |
| Create spaces/lists | ✅    | ✅    | ❌     | ❌    |
| Create/edit tasks   | ✅    | ✅    | ✅     | ❌    |
| Create comments     | ✅    | ✅    | ✅     | ❌    |
| View everything     | ✅    | ✅    | ✅     | ✅    |

## All Endpoints

### Auth
| Method | Route                        | Description        |
|--------|------------------------------|--------------------|
| POST   | /api/v1/auth/register        | Register new user  |
| POST   | /api/v1/auth/login           | Login (email+pass) |
| POST   | /api/v1/auth/refresh         | Refresh token      |
| GET    | /api/v1/auth/me              | Get current user   |
| PATCH  | /api/v1/auth/me              | Update profile     |

### Workspaces
| Method | Route                                              | Description         |
|--------|-----------------------------------------------------|---------------------|
| POST   | /api/v1/workspaces/                                 | Create workspace    |
| GET    | /api/v1/workspaces/                                 | List my workspaces  |
| GET    | /api/v1/workspaces/{workspace_id}                   | Get workspace       |
| PATCH  | /api/v1/workspaces/{workspace_id}                   | Update workspace    |
| DELETE | /api/v1/workspaces/{workspace_id}                   | Delete workspace    |
| GET    | /api/v1/workspaces/{workspace_id}/members           | List members        |
| GET    | /api/v1/workspaces/{workspace_id}/members/search    | Search members      |
| POST   | /api/v1/workspaces/{workspace_id}/members           | Invite member       |
| PATCH  | /api/v1/workspaces/{workspace_id}/members/{id}/role | Update member role  |
| DELETE | /api/v1/workspaces/{workspace_id}/members/{id}      | Remove member       |

### Spaces
| Method | Route                                                  | Description       |
|--------|--------------------------------------------------------|-------------------|
| POST   | /api/v1/workspaces/{workspace_id}/spaces/              | Create space      |
| GET    | /api/v1/workspaces/{workspace_id}/spaces/              | List spaces       |
| GET    | /api/v1/workspaces/{workspace_id}/spaces/paginated     | List paginated    |
| GET    | /api/v1/workspaces/{workspace_id}/spaces/{space_id}    | Get space         |
| PATCH  | /api/v1/workspaces/{workspace_id}/spaces/{space_id}    | Update space      |
| DELETE | /api/v1/workspaces/{workspace_id}/spaces/{space_id}    | Delete space      |

### Lists
| Method | Route                                                  | Description       |
|--------|--------------------------------------------------------|-------------------|
| POST   | /api/v1/workspaces/{workspace_id}/lists/               | Create list       |
| GET    | /api/v1/workspaces/{workspace_id}/lists/?space_id=...  | List lists        |
| GET    | /api/v1/workspaces/{workspace_id}/lists/paginated      | List paginated    |
| GET    | /api/v1/workspaces/{workspace_id}/lists/{list_id}      | Get list          |
| PATCH  | /api/v1/workspaces/{workspace_id}/lists/{list_id}      | Update list       |
| DELETE | /api/v1/workspaces/{workspace_id}/lists/{list_id}      | Delete list       |

### Tasks
| Method | Route                                                           | Description       |
|--------|-----------------------------------------------------------------|-------------------|
| POST   | /api/v1/workspaces/{workspace_id}/tasks/                        | Create task       |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/?status=&priority=&...  | Filter tasks      |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/search?q=...            | Search tasks      |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/paginated               | List paginated    |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/{task_id}               | Get task          |
| PATCH  | /api/v1/workspaces/{workspace_id}/tasks/{task_id}               | Update task       |
| PATCH  | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/status        | Update status     |
| DELETE | /api/v1/workspaces/{workspace_id}/tasks/{task_id}               | Delete task       |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/subtasks      | List subtasks     |
| POST   | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/subtasks      | Create subtask    |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/activity      | Task activity log |

### Comments
| Method | Route                                                                           | Description      |
|--------|---------------------------------------------------------------------------------|------------------|
| POST   | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/comments/                     | Add comment      |
| GET    | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/comments/                     | List comments    |
| PATCH  | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/comments/{comment_id}         | Edit comment     |
| DELETE | /api/v1/workspaces/{workspace_id}/tasks/{task_id}/comments/{comment_id}         | Delete comment   |

### Notifications
| Method | Route                                                              | Description     |
|--------|--------------------------------------------------------------------|-----------------|
| GET    | /api/v1/workspaces/{workspace_id}/notifications/                   | List notifs     |
| POST   | /api/v1/workspaces/{workspace_id}/notifications/{notif_id}/read    | Mark read       |
| POST   | /api/v1/workspaces/{workspace_id}/notifications/read-all           | Mark all read   |

### WebSocket
| Protocol | Route                                          | Description           |
|----------|-------------------------------------------------|-----------------------|
| WS       | /api/v1/ws/{workspace_id}?token=JWT             | Realtime events       |

### Favourites
| Method | Route                                                          | Description      |
|--------|----------------------------------------------------------------|------------------|
| POST   | /api/v1/workspaces/{workspace_id}/favourites/                  | Add favourite    |
| GET    | /api/v1/workspaces/{workspace_id}/favourites/?entity_type=...  | List favourites  |
| DELETE | /api/v1/workspaces/{workspace_id}/favourites/{favourite_id}    | Remove favourite |

### Labels
| Method | Route                                                          | Description      |
|--------|----------------------------------------------------------------|------------------|
| POST   | /api/v1/workspaces/{workspace_id}/labels/                      | Create label     |
| GET    | /api/v1/workspaces/{workspace_id}/labels/                      | List labels      |
| PATCH  | /api/v1/workspaces/{workspace_id}/labels/{label_id}            | Update label     |
| DELETE | /api/v1/workspaces/{workspace_id}/labels/{label_id}            | Delete label     |

### Dashboard
| Method | Route                                                  | Description       |
|--------|--------------------------------------------------------|-------------------|
| GET    | /api/v1/workspaces/{workspace_id}/dashboard/           | Workspace stats   |

### Dev (protected)
| Method | Route                                                  | Description       |
|--------|--------------------------------------------------------|-------------------|
| POST   | /api/v1/dev/mock/seed                                  | Seed mock data    |
| POST   | /api/v1/dev/mock/reset                                 | Reset all data    |
| GET    | /api/v1/dev/mock/status                                | Collection counts |
| GET    | /api/v1/dev/workspaces/{workspace_id}/events           | Activity log      |

## Pagination

Two pagination modes available on Tasks, Spaces, and Lists:

### Classic (skip/limit)
```
GET /api/v1/workspaces/{id}/tasks/?skip=0&limit=20
→ Returns: [ task1, task2, ... ]
```

### Page-based (recommended)
```
GET /api/v1/workspaces/{id}/tasks/paginated?page=1&page_size=10
→ Returns:
{
  "data": [ task1, task2, ... ],
  "total": 52,
  "page": 1,
  "page_size": 10,
  "total_pages": 6
}
```

## Member Search (for @mention autocomplete)

```
GET /api/v1/workspaces/{id}/members/search?q=a
→ Returns members whose username starts with "a" (case-insensitive)
[
  { "id": "...", "username": "Alice", "email": "alice@test.com" },
  { "id": "...", "username": "Adam", "email": "adam@test.com" }
]
```

## WebSocket Events

Connect: `ws://localhost:8001/api/v1/ws/{workspace_id}?token=ACCESS_TOKEN`

Events received:
- `task.created` / `task.updated` / `task.deleted`
- `comment.created`
- `notification.created`
- `space.created` / `space.updated` / `space.deleted`

## Key Features

- **Soft delete**: All documents use `is_deleted` flag, never hard deleted (except via dev/reset)
- **Soft delete recovery**: Favourites are restored instead of recreated after soft delete
- **Audit fields**: `created_by`, `updated_by`, `created_at`, `updated_at` on all documents
- **Multi-tenant isolation**: Every query filters by `workspace_id` + `is_deleted: false`
- **List-defined statuses**: Each List defines its own statuses (e.g. TODO, DOING, DONE)
- **Subtasks**: Tasks can have subtasks via `parent_task_id`, with `subtasks_count` maintained
- **Mentions validation**: Comments validate that @username exists in the body before accepting mentions (case-insensitive)
- **Member search**: Search workspace members by username prefix for @mention autocomplete
- **Activity log**: Events collection tracks all mutations for audit/realtime
- **Page-based pagination**: Tasks, Spaces, Lists support paginated responses with total count and page metadata

## Setup (Windows + VS Code)

### 1. Prerequisites
- Python 3.11+
- MongoDB running locally (or Docker: `docker run -d -p 27017:27017 mongo`)

### 2. Install
```bash
cd taskbrain-backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install bcrypt==4.0.1
```

### 3. Configure
```bash
copy .env.example .env
```

### 4. Run
```bash
uvicorn app.main:app --reload --port 8001
```

### 5. API Docs
- Swagger: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

### 6. Seed mock data
```
POST http://localhost:8001/api/v1/dev/mock/seed
```
Login: `alice@test.com` / `pass123`

### 7. Auth in Swagger
1. Register or Login → copy `access_token`
2. Click Authorize (🔒) → paste token
3. All protected endpoints now work

## Project Structure

```
taskbrain-backend/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Settings (pydantic-settings)
│   ├── core/
│   │   ├── database.py            # Motor connection + indexes
│   │   ├── security.py            # JWT + bcrypt
│   │   ├── dependencies.py        # get_current_user (HTTPBearer)
│   │   ├── exceptions.py          # Custom exceptions + handlers
│   │   └── constants.py           # Roles, statuses, event types
│   ├── models/                    # Document factory functions
│   ├── schemas/                   # Pydantic request/response schemas
│   ├── repositories/              # Base + per-collection repos (soft delete)
│   ├── services/                  # Business logic + RBAC checks
│   ├── api/v1/
│   │   ├── router.py              # Main v1 router
│   │   └── endpoints/             # All route handlers
│   └── utils/                     # Helpers
├── scripts/                       # init_db, create_indexes, seed_data
├── tests/                         # pytest async tests
├── .env / .env.example
├── requirements.txt
└── README.md
```

## MongoDB Collections

| Collection         | Description                      |
|--------------------|----------------------------------|
| users              | Global user accounts             |
| workspaces         | Tenants (with slug)              |
| workspace_members  | User ↔ Workspace + role          |
| spaces             | High-level containers            |
| lists              | Task containers (own statuses)   |
| tasks              | Central entity (+ subtasks)      |
| comments           | On tasks (with @mentions)        |
| notifications      | User inbox (workspace-scoped)    |
| events             | Activity log (audit + realtime)  |
| favourites         | User bookmarks (space/list/task) |
| labels             | Custom labels per workspace      |