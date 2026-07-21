from fastapi import FastAPI

from errors import register_exception_handlers
from routers import projects, secrets, users

app = FastAPI(title="Secret Share API")

register_exception_handlers(app)

app.include_router(users.router)
app.include_router(projects.router)
app.include_router(secrets.router)


@app.get("/health")
async def health():
    return { "status": "ok" }