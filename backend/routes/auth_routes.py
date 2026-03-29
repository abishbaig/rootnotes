from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.dependency import get_db
from schemas.user_schema import UserRegister, UserLogin, UserResponse
from services.auth_services import create_user, login_user
import logging
from typing import Annotated
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RegisterResponse(BaseModel):
    message: str
    data: UserResponse


# Define the API router for authentication-related endpoints with a prefix and tags for documentation purposes
router = APIRouter(prefix="/auth", tags=["Authentication"])


# Define the API endpoint for user registration. It accepts a UserCreate object in the request body, uses the get_db dependency to obtain a database session, and returns a UserResponse object representing the registered user.
@router.post(
    "/register",
    response_model=RegisterResponse,
    summary="Register a new user",
    description="Register a new user with a name, email, and password",
)
def register_user_api(user: UserRegister, db: Annotated[Session, Depends(get_db)]):
    try:
        logger.info(f"Registering user: {user.email}")
        # Call the service function to create a new user in the database
        user_data = create_user(db, user)
        return {"message": "User registered successfully", "data": user_data}
    except Exception as e:
        # Log the error and return a generic error message to the client
        logger.error(f"Error occurred while registering user: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while registering the user."
        )


@router.post(
    "/login",
    summary="User login",
    description="Authenticate a user and return an access token",
)
def login_user_api(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
):
    # This endpoint will handle user login and return an access token upon successful authentication. The implementation of the login logic is not provided in this snippet, but it would typically involve verifying the user's credentials and generating a JWT token if the credentials are valid.
    try:
        logger.info(f"Logging in user: {form_data.username}")
        return login_user(db, email=form_data.username, password=form_data.password)
    except Exception as e:
        logger.error(f"Error occurred while logging in user: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while logging in the user."
        )
