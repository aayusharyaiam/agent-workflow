# FastAPI starter

Copy this folder into a scratch project, then use a project-local Python virtual environment:

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest
.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Visit `http://127.0.0.1:8000/docs` for the schema and `http://127.0.0.1:8000/health` for the route. Keep blocking I/O off the event loop: use an async client in an `async def` handler, or use sync routes for a blocking client.
