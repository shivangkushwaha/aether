import uuid
import logging

from fastapi import FastAPI, Request

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler,
)

from app.api.health import router as health_router
from app.api import orders
from app.api import customers
from app.api import returns
from app.api import refunds
from app.api import approvals
from app.api import refund_execution
from app.api import refund_reconciliation
from app.api.chat import router as chat_router
from app.api import auth

from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import HTMLResponse


from app.core.logging_config import setup_logging
from app.core.config import settings


setup_logging(debug=settings.DEBUG)

logger = logging.getLogger(__name__)
logger.info("AETHER application starting")

app = FastAPI(
    title=settings.APP_NAME,
    description="AETHER Autonomous Customer Support Intelligence",
    version="0.1.0",
    docs_url=None,
)
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)



@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():

    swagger_response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - API Documentation",
        swagger_css_url=(
            "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"
        ),
        swagger_ui_parameters={
            "deepLinking": True,
            "displayRequestDuration": True,
            "filter": True,
            "persistAuthorization": True,
            "docExpansion": "partial",
            "defaultModelsExpandDepth": 1,
            "defaultModelExpandDepth": 2,
            "syntaxHighlight": {
                "theme": "obsidian",
            },
        },
    )

    html = swagger_response.body.decode("utf-8")

    html = html.replace(
        "</head>",
        '<link rel="stylesheet" href="/static/swagger-dark.css"></head>',
    )

    theme_script = """
    <script>
    (() => {
        const themes = ["dark", "light", "midnight"];
        const labels = {
            dark: "🌙 Dark",
            light: "☀️ Light",
            midnight: "🌌 Midnight"
        };

        const saved = localStorage.getItem("aether-theme");
        let current = themes.includes(saved) ? saved : "dark";

        function applyTheme() {
            document.body.dataset.aetherTheme = current;

            const switcher = document.getElementById(
                "aether-theme-switcher"
            );

            if (switcher) {
                switcher.value = current;
            }
        }

        function createSwitcher() {
            if (!document.body || document.getElementById(
                "aether-theme-switcher"
            )) return;

            const select = document.createElement("select");
            select.id = "aether-theme-switcher";
            select.setAttribute("aria-label", "Choose Swagger theme");

            themes.forEach(theme => {
                const option = document.createElement("option");
                option.value = theme;
                option.textContent = labels[theme];
                select.appendChild(option);
            });

            select.addEventListener("change", event => {
                current = event.target.value;
                localStorage.setItem("aether-theme", current);
                applyTheme();
            });

            document.body.appendChild(select);
            applyTheme();
        }

        if (document.readyState === "loading") {
            document.addEventListener(
                "DOMContentLoaded",
                createSwitcher
            );
        } else {
            createSwitcher();
        }
    })();
    </script>
    """

    html = html.replace("</body>", theme_script + "</body>")

    return HTMLResponse(content=html)


# Register global exception handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)


# Request ID middleware
@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    return response


# Register API routers
app.include_router(health_router)
app.include_router(orders.router, prefix="/api/v1")
app.include_router(customers.router, prefix="/api/v1")
app.include_router(returns.router, prefix="/api/v1")
app.include_router(refunds.router,prefix="/api/v1")
app.include_router(approvals.router,prefix="/api/v1")
app.include_router(refund_execution.router,prefix="/api/v1")
app.include_router(refund_reconciliation.router,prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")

@app.get("/")
async def root(request: Request):
    from app.schemas.responses import success_response

    return success_response(
        message="AETHER API is running",
        data={
            "project": "AETHER",
            "status": "running",
        },
        request=request,
    )


@app.get("/health")
async def health_check(request: Request):
    from app.schemas.responses import success_response

    return success_response(
        message="Application is healthy",
        data={
            "application": settings.APP_NAME,
            "environment": settings.APP_ENV,
        },
        request=request,
    )