from fastapi import FastAPI
import uvicorn
from core.database import engine, Base
from core.config import settings
from routes.note_routes import router as note_router

# Initialize the FastAPI application
app = FastAPI(debug=settings.DEBUG, title=settings.APP_NAME)

# Create database tables
Base.metadata.create_all(bind=engine)

# Include Routes
app.include_router(note_router)

if __name__ == "__main__":
    uvicorn.run(app,host='0.0.0.0',port=8000, reload=True)