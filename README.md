**No AI** used in the development of this project

<img src="assets/No_AI_code.svg" alt="No AI code" width="100">

### A CRUD Application made with FastAPI for learning purposes

User should be able to:

- Register Account
- Login to Account
- Create Loan Request under account
- Fund other user's loans
- Cancel/Delete Loan Request
- View specific user's profile?

Possible Layout/structure:
src/app

- routes/
  - users.py (/register, /delete)
  - loans.py (/create, /list, /fund, /delete)
- tables.py (SQLModel subclasses)
- database.py (SessionDep, engine)
- `__init__.py`
- auth.py (OAuth2 Scheme)
- main.py (FastAPI() instance lives here)

### How to Run

1. Create a `.env` file in the root directory with

```
JWT_ENCODE_KEY=<output of `openssl rand -hex 32`>
```

2. `fastapi run`
