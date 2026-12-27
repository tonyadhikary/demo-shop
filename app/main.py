import os

from fastapi import FastAPI

from app.fault import add_fault
from app.metrics import add_metrics

PRODUCTS = [
    {"id": 1, "name": "Notebook", "price": 120},
    {"id": 2, "name": "Reading lamp", "price": 850},
    {"id": 3, "name": "Water bottle", "price": 400},
]


def create_app() -> FastAPI:
    version = os.environ.get("APP_VERSION", "dev")
    app = FastAPI(title="Demo shop", version=version)
    add_fault(app)  # first, so that the metrics count its effects
    add_metrics(app, version)

    @app.get("/")
    def home():
        return {"service": "demo-shop", "version": version}

    @app.get("/products")
    def products():
        return PRODUCTS

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    return app


app = create_app()
