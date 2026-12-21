from fastapi import FastAPI

from insurance.routes import policy_router


def create_app() -> FastAPI:
    app = FastAPI(title="Home Insurance Policy API", version="1.0.0")
    app.include_router(policy_router)
    return app


app = create_app()