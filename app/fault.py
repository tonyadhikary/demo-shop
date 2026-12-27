"""Breaks this service on purpose, to show that Launchpad undoes a bad release."""

import asyncio
import os
from itertools import count

from fastapi.responses import PlainTextResponse

from app.metrics import IGNORED

FAULT = "hangs"  # or "errors", "slow", "page", "hangs"
SECONDS = 0.8
FOREVER = 3600


class FaultMiddleware:
    def __init__(self, app):
        self.app = app
        self.requests = count()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] not in IGNORED:
            if FAULT == "slow":
                await asyncio.sleep(SECONDS)
            elif FAULT == "hangs":
                await asyncio.sleep(FOREVER)
            elif (FAULT == "errors" and next(self.requests) % 5 < 2) or (FAULT == "page" and scope["path"] == "/products"):
                await PlainTextResponse("Broken on purpose", status_code=500)(scope, receive, send)
                return
        await self.app(scope, receive, send)


def add_fault(app) -> None:
    # The tests on GitHub would find the fault and stop the release.
    if "KUBERNETES_SERVICE_HOST" in os.environ:
        app.add_middleware(FaultMiddleware)
