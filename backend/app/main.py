from fastapi import FastAPI, Request
import uvicorn
from core.database import engine, Base
from core.config import getAppConfig
from routes.note_routes import router as note_router
from routes.auth_routes import router as auth_router
from time import time
from fastapi.middleware.cors import CORSMiddleware
import logging
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

appConfig = getAppConfig()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Initialize the FastAPI application
app = FastAPI(debug=appConfig.DEBUG, title=appConfig.APP_NAME)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=appConfig.ALLOWED_ORIGINS,
    allow_credentials=True, # Allow cookies to be included in cross-origin requests (necessary for refresh token handling)
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routes
app.include_router(note_router,prefix="/api/v1")
app.include_router(auth_router,prefix="/api/v1")

# Custom exception handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = {}
    for error in exc.errors():
        logger.error(f"Validation error: {error}")
        errors[error['loc'][-1]] = error['msg']
    
    return JSONResponse(
        {'detail': 'Validation error', 'errors': errors},
        status_code=422
    )

# Request Middleware for logging incoming requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Log the incoming request method and URL
    start_time = time()
    logger.info(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    # Log the time taken to process the request
    process_time = time() - start_time
    logger.info(f"Request processed in {process_time:.4f} seconds")
    return response


# Run the application using Uvicorn when this script is executed directly
if __name__ == "__main__":
    uvicorn.run(app,host='0.0.0.0',port=8000)