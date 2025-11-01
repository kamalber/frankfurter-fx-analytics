import logging
from fastapi import FastAPI
from .routes import health, summary

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Frankfurter FX Analytics Service",
    description="EUR→USD exchange rate analytics with fallback support",
    version="1.0.0"
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(summary.router, tags=["Summary"])


@app.on_event("startup")
async def startup_event():
    logger.info("Starting Frankfurter FX Analytics Service")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Frankfurter FX Analytics Service")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
