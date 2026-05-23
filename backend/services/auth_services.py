from sqlalchemy.orm import Session
from models.auth_model import User
from models.session_model import Sessions
from schemas.user_schema import UserResponse, UserRegister
from fastapi.responses import JSONResponse
from core.security import (
    create_refresh_token,
    hash_password,
    verify_password,
    create_access_token,
)
from core.security import decode_access_token
from fastapi import HTTPException, Request, Response
from core.config import getAppConfig
from user_agents import parse

app_config = getAppConfig()


def create_user(db: Session, user: UserRegister) -> UserResponse:
    # Check if a user with the same email already exists in the database
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        # If a user with the same email exists, return a JSON response with an error message and a 400 status code
        return JSONResponse(
            status_code=400,
            content={"message": "A user with this email already exists."},
        )

    # Create a new User instance with the provided data
    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(
            user.password
        ),  # Hash the password before storing it in the database
    )

    # Add the new user to the database session and commit the transaction
    db.add(new_user)
    db.commit()
    db.refresh(
        new_user
    )  # Refresh the instance to get the generated ID and other fields

    # Return a UserResponse object containing the user's data (excluding the password)
    return UserResponse.model_validate(new_user)


# This function handles user login by verifying the provided email and password against the stored user data in the database. If the credentials are valid, it would typically generate and return an access token for authenticated sessions. The implementation of token generation is not included in this snippet, but it would involve creating a JWT token with the user's information and signing it with a secret key.
def login_user(
    db: Session, email: str, password: str, response: Response, request: Request
):
    # Query the database for a user with the provided email
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password):
        return JSONResponse(
            status_code=401, content={"message": "Invalid email or password."}
        )

    # Parse the user agent from the request headers to get device information
    user_agent = parse(request.headers.get("User-Agent", ""))
    device_info = f"{user_agent.device.family} on {user_agent.os.family} - {user_agent.browser.family} with IP: {request.client.host}"

    payload = {"id": user.id, "email": user.email, "name": user.name}
    access_token = create_access_token(payload, app_config.ACCESS_TOKEN_EXPIRE_MINUTES)

    new_session = Sessions(
        user_id=user.id,
        device_info=device_info,
    )

    db.add(new_session)

    """
        Flush the session to generate the session ID before creating the refresh token,
        allowing us to include the session ID in the refresh token payload for better tracking
        and security monitoring. This ensures that we can associate the refresh token with a
        specific session in the database, enabling us to detect and handle token reuse or
        compromise effectively.
    """
    db.flush()

    refresh_token_payload = payload.copy()
    refresh_token_payload["session_id"] = new_session.id
    refresh_token = create_refresh_token(
        refresh_token_payload, app_config.REFRESH_TOKEN_EXPIRE_DAYS
    )

    new_session.refresh_token = refresh_token
    db.commit()
    db.refresh(new_session)

    # Set the refresh token as an HTTP-only cookie in the response
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=app_config.SECURE_COOKIES,
        samesite="lax",
    )

    new_session.token_compromised = (
        False  # Reset token compromised status on successful login
    )
    db.commit()
    db.refresh(new_session)

    return {"access_token": access_token, "token_type": "bearer"}


# This function handles refreshing the access token using a valid refresh token. It takes the user's ID as input, queries the database for the user, and if found, verifies the refresh token. If the refresh token is valid, it generates a new access token and returns it. If the refresh token is invalid or if the user is not found, it raises an HTTPException with a 401 status code.
def refresh_access_token(
    db: Session, refresh_token: str, response: Response, request: Request
):
    try:
        payload = decode_access_token(refresh_token)
    except HTTPException:
        raise HTTPException(status_code=401, detail="Invalid refresh token.")

    user_id = payload.get("id")
    session_id = payload.get(
        "session_id"
    )  # Get session ID from the refresh token payload
    if user_id is None or session_id is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token payload.")

    session = (
        db.query(Sessions)
        .filter(Sessions.user_id == user_id, Sessions.id == session_id)
        .first()
    )

    if not session:
        raise HTTPException(
            status_code=401,
            detail="Session not found or that User does not exist.",
        )
    if session.refresh_token != refresh_token:
        response.delete_cookie(
            key="refresh_token"
        )  # Remove the invalid refresh token cookie
        session.refresh_token = None  # Invalidate the refresh token in the database
        session.token_compromised = (
            True  # Mark the token as compromised for security monitoring
        )
        db.commit()
        db.refresh(session)

        raise HTTPException(
            status_code=401,
            detail="Token Reuse Detected: The provided refresh token does not match the one stored in the database. Session Revoked !",
        )

    new_payload = {
        "id": session.user_id,
        "email": session.user.email,
        "name": session.user.name,
    }
    new_access_token = create_access_token(
        new_payload, app_config.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    new_refresh_token_payload = new_payload.copy()
    new_refresh_token_payload["session_id"] = (
        session.id
    )  # Include session ID in the new refresh token payload for better tracking
    new_refresh_token = create_refresh_token(
        new_refresh_token_payload, app_config.REFRESH_TOKEN_EXPIRE_DAYS
    )

    # Update the user's refresh token in the database
    session.refresh_token = new_refresh_token
    db.commit()
    db.refresh(session)

    # Set the new refresh token as an HTTP-only cookie in the response
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=app_config.SECURE_COOKIES,
        samesite="lax",
    )

    return {"access_token": new_access_token, "token_type": "bearer"}


# This function handles user logout by invalidating the user's refresh token in the database. It takes the user's ID as input, queries the database for the user, and if found, sets the refresh token to None to effectively log the user out. If the user is not found, it raises an HTTPException with a 404 status code.
def logout_user(db: Session, user_id: int, request: Request):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token is missing.")

    payload = decode_access_token(refresh_token)
    session_id = payload.get("session_id")
    if session_id is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token payload.")

    session = (
        db.query(Sessions)
        .filter(Sessions.user_id == user_id, Sessions.id == session_id)
        .first()
    )

    if session:
        # Delete Session from the database to log the user out
        session.refresh_token = None  # Invalidate the refresh token in the database
        db.delete(session)
        db.commit()
        return {"message": "User logged out successfully", "status": True}
    else:
        raise HTTPException(status_code=404, detail="User not found")
