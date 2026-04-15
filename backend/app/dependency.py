# Dependency to get DB session
from core.database import SessionLocal
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from core.security import decode_access_token
from sqlalchemy.orm import Session

from models.auth_model import User
from schemas.user_schema import UserResponse

# This line sets up an OAuth2 password bearer token scheme for authentication. It specifies that the token should be obtained from the "/api/v1/auth/login" endpoint, which is where users will authenticate and receive their access tokens. This scheme will be used in the `authenticate_user` function to extract and validate the token from incoming requests.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", scheme_name="JWT", description="JWT token authentication using the /api/v1/auth/login endpoint to obtain access tokens.", refreshUrl="/api/v1/auth/refresh", auto_error=True)

# This function is a FastAPI dependency that handles user authentication by validating the provided access token. It uses the `decode_access_token` function to decode the token and extract the user ID. If the token is valid, it returns the user ID; otherwise, it raises appropriate HTTP exceptions for invalid or expired tokens.
def authenticate_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = decode_access_token(token)
        user_id: int = payload.get("id")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        return user_id
    except HTTPException:
        raise
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired"
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


# This function is a FastAPI dependency that provides a database session to route handlers. It creates a new session, yields it for use in the route, and ensures that the session is closed after the request is processed, preventing potential database connection leaks.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# This function is a FastAPI dependency that retrieves the current authenticated user's information from the database. It depends on the `authenticate_user` function to get the user ID from the access token and the `get_db` function to access the database session. It queries the database for the user with the given ID and returns a `UserResponse` object if found. If the user is not found or if there are issues with the token, it raises appropriate HTTP exceptions.
def get_current_user(
    user_id: int = Depends(authenticate_user), db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse.model_validate(user)

    except HTTPException as e:
        raise e
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired"
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )