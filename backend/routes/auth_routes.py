from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.dependency import get_db
from schemas.user_schema import UserRegister, UserLogin, UserResponse
from services.auth_services import create_user, get_current_user, login_user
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

# This endpoint will handle user login and return an access token upon successful authentication. 
@router.post(
    "/login",
    summary="User login",
    description="Authenticate a user and return an access token",
)
def login_user_api(
    data: dict,
    db: Annotated[Session, Depends(get_db)],
):
    # This endpoint will handle user login and return an access token upon successful authentication. 
    try:
        logger.info(f"Logging in user: {data.get('email')}")
        return login_user(db, email=data.get('email'), password=data.get('password'))
    except Exception as e:
        logger.error(f"Error occurred while logging in user: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while logging in the user."
        )

# This endpoint will retrieve the currently authenticated user's information based on the provided access token. The implementation of the logic is to decode the token and fetch the user's information from the database would typically involve decoding the JWT token to extract the user's ID and then querying the database for the user's details.
@router.get("/me", summary="Get current user", description="Get the currently authenticated user's information")
def get_current_user_api(data: dict, db: Annotated[Session, Depends(get_db)]):
    try:
        logger.info("Retrieving current user information")
        
        headers = data.get("headers", {}).get("Authorization", "")
        if headers.startswith("Bearer "):
            token = headers[7:]  # Remove "Bearer " prefix
        else:
            token = data.get("token")
        
        if not token:
            raise HTTPException(status_code=400, detail="Token is required")
        return get_current_user(db, token)
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error occurred while retrieving current user: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while retrieving the current user."
        )
