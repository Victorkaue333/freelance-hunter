import os
import tempfile
from pathlib import Path

# Antes de importar app.db: os testes nunca tocam o banco local em backend/data.
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(tempfile.mkdtemp()) / 'test.db').as_posix()}"
