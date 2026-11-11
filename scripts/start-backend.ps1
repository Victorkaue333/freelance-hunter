Set-Location (Join-Path $PSScriptRoot '..\backend')
if (-not (Test-Path '.venv')) { py -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -e '.[dev]'
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
