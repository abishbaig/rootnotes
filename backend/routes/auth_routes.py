from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from app.dependency import get_db, get_current_user
from models.session_model import Sessions
from schemas.user_schema import UserRegister, UserResponse
from services.auth_services import (
    create_user,
    login_user,
    logout_user,
    refresh_access_token,
)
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
    except HTTPException:
        raise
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
    description="Authenticate a user and return an access token and refresh token upon successful login",
)
def login_user_api(
    data: dict,
    db: Annotated[Session, Depends(get_db)],
    response: Response,
    request: Request,
):
    # This endpoint will handle user login and return an access token upon successful authentication.
    try:
        logger.info(f"Logging in user: {data.get('email')}")
        return login_user(
            db,
            email=data.get("email"),
            password=data.get("password"),
            response=response,
            request=request,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error occurred while logging in user: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while logging in the user."
        )


# This endpoint will handle user logout by invalidating the user's refresh token in the database. It requires the user to be authenticated and uses the get_current_user dependency to retrieve the current user's information. The implementation of the logic is to set the user's refresh token to None in the database, effectively logging them out.
@router.post(
    "/logout",
    summary="User logout",
    description="Logout the currently authenticated user by invalidating their refresh token",
)
def logout_user_api(
    response: Response,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    request: Request,
):
    try:
        logger.info(f"Logging out user: {current_user.email}")
        result = logout_user(db, user_id=current_user.id, request=request)
        # Delete the refresh token cookie from the client's browser
        response.delete_cookie(key="refresh_token")
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error occurred while logging out user: {e}")
        raise HTTPException(
            status_code=500, detail="An error occurred while logging out the user."
        )


# This endpoint will handle refreshing the access token using a valid refresh token. It requires the user to be authenticated and uses the get_current_user dependency to retrieve the current user's information. The implementation of the logic is to verify the refresh token and generate a new access token if the refresh token is valid.
@router.post(
    "/refresh",
    summary="Refresh access token",
    description="Refresh the access token using a valid refresh token",
)
def refresh_access_token_api(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    response: Response,
):
    try:
        logger.info("Refreshing access token")
        # Extract the refresh token from the request cookies
        refresh_token = request.cookies.get("refresh_token")
        if not refresh_token:
            raise HTTPException(status_code=401, detail="Refresh token is missing.")

        refreshed_token = refresh_access_token(
            db, refresh_token=refresh_token, response=response, request=request
        )
        return refreshed_token
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error occurred while refreshing access token: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while refreshing the access token.",
        )


# This endpoint will retrieve the currently authenticated user's information based on the provided access token. The implementation of the logic is to decode the token and fetch the user's information from the database would typically involve decoding the JWT token to extract the user's ID and then querying the database for the user's details.
@router.get(
    "/me",
    summary="Get current user",
    description="Get the currently authenticated user's information",
)
def get_current_user_api(
    currentUser: Annotated[UserResponse, Depends(get_current_user)],
):
    try:
        logger.info("Retrieving current user information")
        return currentUser
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error occurred while retrieving current user: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while retrieving the current user.",
        )


# This endpoint will retrieve a list of active sessions for the currently authenticated user. The implementation of the logic is to query the database for sessions associated with the user's ID and return them in the response. This allows users to see all their active sessions and manage them if needed.
@router.get(
    "/sessions",
    summary="Get active sessions",
    description="Get a list of active sessions for the currently authenticated user",
)
def get_active_sessions_api(
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    try:
        logger.info(f"Retrieving active sessions for user: {current_user.email}")
        # Query the database for active sessions associated with the current user
        sessions = db.query(Sessions).filter(Sessions.user_id == current_user.id).all()
        return {"sessions": sessions}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error occurred while retrieving active sessions: {e}")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while retrieving active sessions.",
        )
