from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI

from app.routes.admin_routes import router as admin_router
from app.routes.auth_routes import router as auth_router
from app.routes.comment_routes import router as comment_router
from app.routes.interaction_routes import router as interaction_router
from app.routes.notification_routes import router as notification_router
from app.routes.post_routes import router as post_router
from app.routes.search_routes import router as search_router
from app.routes.upload_routes import router as upload_router
from app.routes.user_routes import router as user_router


def create_app() -> FastAPI:
    app = FastAPI(title="ArchiShare API", version="0.1.0")
    app.include_router(auth_router)
    app.include_router(user_router)
    app.include_router(post_router)
    app.include_router(comment_router)
    app.include_router(interaction_router)
    app.include_router(upload_router)
    app.include_router(search_router)
    app.include_router(notification_router)
    app.include_router(admin_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
