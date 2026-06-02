import uuid

from redis.exceptions import RedisError
from sqlalchemy.orm import Session
from models.auth_model import User
from schemas.user_schema import UserResponse, UserRegister
from fastapi.responses import JSONResponse
from core.security import (
    create_refresh_token,
    hash_password,
    verify_password,
    create_access_token,
)
from core.security import decode_jwt_token
from fastapi import HTTPException, Request, Response
from core.config import getAppConfig
from core.redis_client import redis_client
from user_agents import parse

app_config = getAppConfig()


# This Function sets the expiration time for refresh tokens in seconds based on the configuration value for refresh token expiration in days. It multiplies the number of days by the number of seconds in a day (24 hours * 60 minutes * 60 seconds) to calculate the total expiration time in seconds. This value is used when setting the expiration time for refresh tokens in Redis and when setting the max_age for the refresh token cookie in the response.
def _refresh_ttl_seconds() -> int:
    return app_config.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60


# This function generates a unique session ID using the uuid library. It creates a new UUID (Universally Unique Identifier) and converts it to a string format. This session ID is used to identify and manage user sessions in the authentication system, allowing for features like session tracking, token revocation, and active session management.
def _session_key(session_id: str) -> str:
    return f"session:{session_id}"


# This function generates a user-specific key for storing active session IDs in Redis. It takes the user's ID as input and returns a string in the format "user:{user_id}:sessions". This key is used to store and manage the set of active session IDs associated with a specific user, allowing for efficient retrieval and management of user sessions in the authentication system.
def _user_sessions_key(user_id: int) -> str:
    return f"user:{user_id}:sessions"


# This function stores the session state in Redis when a user logs in. It takes the session ID, user ID, device information, and refresh token JTI (JWT ID) as input and stores this information in a Redis hash. The session state includes the user ID, session ID, device information, refresh token JTI, and a flag indicating whether the token has been compromised. The function also sets an expiration time for the session state in Redis and adds the session ID to a set of active sessions for the user.
def _store_session_state(
    session_id: str, user_id: int, device_info: str, refresh_jti: str
) -> None:
    # Generate a Redis key for the session using the session ID
    key = _session_key(session_id)
    # Store the session state in Redis as a hash with the specified fields and values
    redis_client.hset(
        key,
        mapping={
            "user_id": str(user_id),
            "session_id": session_id,
            "device_info": device_info,
            "refresh_jti": refresh_jti,
            "token_compromised": "0",
        },
    )
    # Set the expiration time for the session state in Redis and add the session ID to the set of active sessions for the user
    redis_client.expire(key, _refresh_ttl_seconds())
    # Add the session ID to the set of active sessions for the user in Redis and set the expiration time for the set of active sessions
    redis_client.sadd(_user_sessions_key(user_id), session_id)
    redis_client.expire(_user_sessions_key(user_id), _refresh_ttl_seconds())


# This function clears the session state from Redis when a user logs out or when a session is revoked. It takes the session ID and user ID as input, deletes the session state from Redis using the session key, and removes the session ID from the set of active sessions for the user in Redis. This effectively invalidates the session and prevents further use of any tokens associated with that session.
def _clear_session_state(session_id: str, user_id: int) -> None:
    redis_client.delete(_session_key(session_id))
    redis_client.srem(_user_sessions_key(user_id), session_id)


# This function retrieves the session state from Redis based on the provided session ID. It generates the Redis key for the session using the session ID and retrieves all the fields and values stored in the Redis hash for that session. The function returns a dictionary containing the session state information, which includes details such as the user ID, session ID, device information, refresh token JTI, and token compromised status. If the session state is not found in Redis, it returns an empty dictionary.
def _get_session_state(session_id: str) -> dict[str, str]:
    return redis_client.hgetall(_session_key(session_id))


# This function retrieves the list of active sessions for a user based on their user ID. It generates the Redis key for the user's active sessions and retrieves the set of session IDs associated with that user from Redis. For each session ID, it retrieves the session state using the _get_session_state function and compiles a list of active sessions with their corresponding information. If a session state is not found for a session ID, it removes that session ID from the set of active sessions in Redis. The function returns a list of dictionaries, where each dictionary contains the details of an active session for the user.
def get_active_sessions(user_id: int) -> list[dict[str, str]]:
    session_ids = sorted(redis_client.smembers(_user_sessions_key(user_id)))
    active_sessions: list[dict[str, str]] = []

    for session_id in session_ids:
        session_state = _get_session_state(session_id)
        if not session_state:
            redis_client.srem(_user_sessions_key(user_id), session_id)
            continue
        active_sessions.append(session_state)

    return active_sessions


# This function handles user registration by creating a new user in the database. It takes a UserRegister object as input, checks if a user with the same email already exists, and if not, creates a new User instance with the provided data. The password is hashed before storing it in the database for security reasons. If a user with the same email already exists, it returns a JSON response with an error message and a 400 status code. If the user is successfully created, it returns a UserResponse object containing the user's data (excluding the password).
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


# This function handles user login by authenticating the user's credentials and generating access and refresh tokens. It takes the user's email and password as input, queries the database for a user with the provided email, and verifies the password using the verify_password function. If the credentials are valid, it generates an access token and a refresh token, stores the session state in Redis, and sets the refresh token as an HTTP-only cookie in the response. If the credentials are invalid, it returns a JSON response with an error message and a 401 status code.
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

    session_id = str(uuid.uuid4())
    refresh_jti = str(uuid.uuid4())
    refresh_token_payload = payload.copy()
    refresh_token_payload["session_id"] = session_id
    refresh_token_payload["jti"] = refresh_jti
    refresh_token = create_refresh_token(
        refresh_token_payload, app_config.REFRESH_TOKEN_EXPIRE_DAYS
    )

    try:
        _store_session_state(session_id, user.id, device_info, refresh_jti)
    except RedisError as exc:
        raise HTTPException(
            status_code=503, detail="Unable to create session state in Redis."
        ) from exc

    # Set the refresh token as an HTTP-only cookie in the response
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=app_config.SECURE_COOKIES,
        samesite="lax",
        max_age=_refresh_ttl_seconds(),
    )

    # ! TODO -----------------------------------------------------------------
    # Debugging Statement to check all session states for the user after login
    active_sessions = get_active_sessions(user.id)
    print(
        f"Active sessions for user {user.id} after login: {[s for s in active_sessions]}"
    )
    # ! ----------------------------------------------------------------------

    return {"access_token": access_token, "token_type": "bearer"}


# This function handles refreshing the access token using a valid refresh token. It takes the refresh token from the request cookies, decodes it to extract the user ID and session ID, and verifies the session state in Redis. If the refresh token is valid and the session is active, it generates a new access token and a new refresh token, updates the session state in Redis with the new refresh token JTI, and sets the new refresh token as an HTTP-only cookie in the response. If the refresh token is invalid or if there are any issues with the session state, it raises an HTTPException with an appropriate error message.
def refresh_access_token(db: Session, refresh_token: str, response: Response):
    try:
        payload = decode_jwt_token(refresh_token)
    except HTTPException:
        raise HTTPException(status_code=401, detail="Invalid refresh token.")

    user_id = payload.get("id")
    session_id = payload.get(
        "session_id"
    )  # Get session ID from the refresh token payload
    if user_id is None or session_id is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token payload.")

    session_state = _get_session_state(session_id)
    if not session_state:
        response.delete_cookie(key="refresh_token")
        raise HTTPException(status_code=401, detail="Session expired or revoked.")

    stored_jti = session_state.get("refresh_jti")
    if stored_jti is None:
        response.delete_cookie(key="refresh_token")
        raise HTTPException(status_code=401, detail="Session expired or revoked.")

    token_jti = payload.get("jti")
    if token_jti is None:
        response.delete_cookie(key="refresh_token")
        raise HTTPException(status_code=401, detail="Invalid refresh token payload.")

    if stored_jti != token_jti:
        response.delete_cookie(key="refresh_token")
        _clear_session_state(session_id, user_id)

        raise HTTPException(
            status_code=401,
            detail="Token reuse detected. Session revoked.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        response.delete_cookie(key="refresh_token")
        _clear_session_state(session_id, user_id)
        raise HTTPException(status_code=401, detail="User not found.")

    new_payload = {
        "id": user.id,
        "email": user.email,
        "name": user.name,
    }
    new_access_token = create_access_token(
        new_payload, app_config.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    new_refresh_token_payload = new_payload.copy()
    new_refresh_token_payload["session_id"] = session_id
    new_refresh_jti = str(uuid.uuid4())
    new_refresh_token_payload["jti"] = new_refresh_jti
    new_refresh_token = create_refresh_token(
        new_refresh_token_payload, app_config.REFRESH_TOKEN_EXPIRE_DAYS
    )

    _store_session_state(
        session_id, user.id, session_state.get("device_info", ""), new_refresh_jti
    )

    # Set the new refresh token as an HTTP-only cookie in the response
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=app_config.SECURE_COOKIES,
        samesite="lax",
        max_age=_refresh_ttl_seconds(),
    )

    # ! TODO -----------------------------------------------------------------
    # Debugging Statement to check all session states for the user after token refresh
    print(
        f"Active sessions for user {user.id} after token refresh: {[s for s in get_active_sessions(user.id)]}"
    )
    # ! ----------------------------------------------------------------------

    return {"access_token": new_access_token, "token_type": "bearer"}


# This function handles user logout by checking the validity of the refresh token and clearing the session state from Redis. It takes the refresh token from the request cookies, decodes it to extract the user ID and session ID, and verifies the session state in Redis. If the refresh token is valid and the session is active, it clears the session state from Redis, effectively logging out the user. If the refresh token is invalid or if there are any issues with the session state, it raises an HTTPException with an appropriate error message.
def logout_user(user_id: int, request: Request):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token is missing.")

    payload = decode_jwt_token(refresh_token)
    session_id = payload.get("session_id")
    if session_id is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token payload.")

    session_state = _get_session_state(session_id)

    if session_state:
        _clear_session_state(session_id, user_id)

        # ! TODO -----------------------------------------------------------------
        print(
            f"Active sessions for user {user_id} after logout: {[s for s in get_active_sessions(user_id)]}"
        )
        # ! ----------------------------------------------------------------------

        return {"message": "User logged out successfully", "status": True}
    else:
        raise HTTPException(status_code=404, detail="User not found")
