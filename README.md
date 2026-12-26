# Demo shop

A small service that shows what [Launchpad](https://github.com/tonyadhikary/launchpad) does: every merged change is
tested, scanned and deployed by itself.

| Address | Answer |
|---|---|
| `/` | Service name and running version |
| `/products` | Three made-up products |
| `/healthz` | Whether the service is up |
| `/metrics` | Numbers for Prometheus |

## Run it

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app.main:app
```

Then open http://localhost:8000/products.
