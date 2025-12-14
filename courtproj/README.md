# CourtProj — Backend Reference

This README documents the code, data model, serializers, permissions, and public API endpoints for the `courtproj` Django backend (app: `cases`). It is intended for developers who need to understand or integrate with the API.

Contents
- Project overview
- Models (fields, choices)
- Serializers (input/output behavior)
- Views & Permissions (who can do what)
- API Endpoints (method, path, auth, payload, example responses)

Project overview
---------------
This project implements a small courtroom-style workflow where users have roles (defendant/plaintiff/juror/judge), can submit cases (arguments + optional evidence file), judges approve or reject, and jurors vote on approved cases.

Models
------
`User` (custom user model)
- Fields: `username`, `email`, `password` (from AbstractUser)
- `role` (choices): `defendant`, `plaintiff`, `juror`, `judge` (default `juror`)

`Case`
- `title` (string)
- `description` (text)
- `evidence` (FileField, optional, uploaded to `evidence/`)
- `submitter` (FK -> `User`)
- `status` (choices): `pending`, `approved`, `rejected`, `closed` (default `pending`)
- `created_at` (datetime)

`Vote`
- `case` (FK -> `Case`)
- `juror` (FK -> `User`)
- `vote` (integer choice): `1` = Guilty, `0` = Not Guilty
- Unique constraint: `(case, juror)` (one vote per juror per case)

Serializers
-----------
- `UserSerializer` — fields: `id`, `username`, `email`, `role`.
- `CaseCreateSerializer` — used for case submission; accepts `title`, `description`, `evidence`.
- `CaseSerializer` — read serializer for cases. Includes `submitter` (as `UserSerializer`), `status`, `created_at`, and a read-only `votes_count` field which counts related `Vote` objects. `status` and `submitter` are read-only.
- `VoteSerializer` — read/write serializer for `Vote`. `juror` and `created_at` are read-only.

Views & Permissions
-------------------
- `SignupView` (`POST /api/auth/signup/`): public. Creates a user via `UserSerializer`. Requires `username` and `password`. Optional `role` (defaults to `juror`).
- `CaseSubmitView` (`POST /api/case/submit/`): `IsAuthenticated`. Uses `CaseCreateSerializer` and sets `submitter` to `request.user` and `status` to `pending`.
- `CaseListView` (`GET /api/case/all/`): `IsAuthenticated`. Returns cases ordered by `-created_at`. Behavior:
  - If `request.user.role == 'juror'`, filters to `status=approved` only.
  - Non-jurors can supply `?status=<status>` query param to filter by status.
- `CaseEditView` (`GET/PATCH/DELETE /api/case/edit/<id>/`): permission `IsSubmitterOrJudge`. Submitter or judge can read/edit/delete.
- `CaseApproveView` (`PATCH /api/case/approve/<id>/`) and `CaseRejectView` (`PATCH /api/case/reject/<id>/`): permission `IsJudge`. These endpoints set case `status` to `approved` or `rejected` respectively and return the serialized case.
- `VoteCreateView` (`POST /api/jury/vote/`): permission `IsJuror`. Accepts `case` and `vote` (0/1). Only allows voting on cases with `status=approved`. Enforces one vote per juror per case via DB constraint; returns 400 if duplicate.
- `VoteResultsView` (`GET /api/jury/results/<id>/`): `IsAuthenticated`. Returns case data and a results object with counts: `guilty`, `not_guilty`, `total_votes`.

API Endpoints (detailed)
------------------------
Authentication
- Obtain tokens (SimpleJWT):
  - POST `/api/token/` — payload: `{ "username": "user", "password": "pass" }`
  - Response: `{ "access": "<token>", "refresh": "<token>" }`
  - To authenticate, send header `Authorization: Bearer <access>`.

User signup
- POST `/api/auth/signup/` (AllowAny)
  - Payload: `{ "username": "u", "password": "p", "email": "e@x.com", "role": "juror" }`
  - Response (201): `UserSerializer` JSON: `{ "id": 1, "username": "u", "email": "e@x.com", "role": "juror" }`

Submit a case
- POST `/api/case/submit/` (auth required)
  - Payload: form-data or JSON: `{ "title": "T", "description": "D", "evidence": <file> }`
  - Creates Case with `submitter=request.user` and `status=pending`.
  - Response (201): created case representation is not guaranteed from `CaseCreateSerializer`, so call `GET /api/case/all/?status=pending` to confirm.

List cases
- GET `/api/case/all/` (auth required)
  - Query params: `?status=pending|approved|rejected|closed` (for non-jurors)
  - Jurors only see `approved` by default.
  - Response (200): list of `CaseSerializer` objects.

Edit case (submitter or judge)
- GET/PATCH/DELETE `/api/case/edit/<id>/` (permission: submitter or judge)
  - PATCH payload example: `{ "title": "New Title" }`
  - Response (200): serialized case.

Approve / Reject (judge only)
- PATCH `/api/case/approve/<id>/` (Judge only)
  - Sets `status="approved"`. Returns serialized case.
- PATCH `/api/case/reject/<id>/` (Judge only)
  - Sets `status="rejected"`. Returns serialized case.

Vote
- POST `/api/jury/vote/` (Juror only)
  - Payload: `{ "case": <case_id>, "vote": 1 }` (1=guilty, 0=not guilty)
  - The view ensures the referenced case is `approved`. Duplicate votes return 400.
  - Response (201): `VoteSerializer` object (includes juror and created_at read-only fields).

Vote results
- GET `/api/jury/results/<case_id>/` (auth required)
  - Response (200): `{ "case": <CaseSerializer>, "results": { "guilty": X, "not_guilty": Y, "total_votes": Z } }

Examples (curl)
----------------
Obtain token:
```bash
curl -s -X POST http://localhost:8000/api/token/ -d 'username=submitter1&password=pass1234'
```

Submit case (authenticated):
```bash
curl -X POST http://localhost:8000/api/case/submit/ \
  -H "Authorization: Bearer <ACCESS>" \
  -F "title=Test Case" -F "description=Details"
```

Judge approves:
```bash
curl -X PATCH http://localhost:8000/api/case/approve/1/ -H "Authorization: Bearer <JUDGE_ACCESS>"
```

File structure pointers
- `cases/models.py` — model definitions for `User`, `Case`, `Vote`.
- `cases/serializers.py` — serializers used by API views.
- `cases/views_auth.py` — `SignupView` implementation.
- `cases/views.py` — main API views.
- `cases/permissions.py` — role-based permission classes: `IsJudge`, `IsJuror`, `IsSubmitterOrJudge`.
- `cases/urls.py` — lists the API routes mounted under `/api/`.
