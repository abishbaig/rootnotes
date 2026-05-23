from pwdlib import PasswordHash
import jwt
from datetime import datetime, timedelta, timezone
from core.config import getAppConfig
from fastapi import HTTPException

settings = getAppConfig()


# This module provides functions for hashing and verifying passwords using bcrypt.
def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    password_hasher = PasswordHash.recommended()
    return password_hasher.hash(password)


# This function takes a plaintext password as input and returns a securely hashed version of the password using bcrypt. The PasswordHash class from the pwdlib library is used to perform the hashing, and the recommended configuration is applied for optimal security.
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a hashed password."""
    password_hasher = PasswordHash.recommended()
    return password_hasher.verify(plain_password, hashed_password)


# This Function Creates a JWT access token with an expiration time. It takes a dictionary of data to encode in the token and an optional expiration time in minutes (default is 30 minutes). The function creates a copy of the input data, calculates the expiration time by adding the specified number of minutes to the current time, and updates the data with the expiration time. Finally, it encodes the data into a JWT token using the secret key and algorithm specified in the application settings.
def create_access_token(data: dict, expire_time_in_mins: int = 30) -> str:
    """Create a JWT access token with an expiration time."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_time_in_mins)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


# This function creates a JWT refresh token with an expiration time. It takes a dictionary of data to encode in the token and an optional expiration time in days (default is 1 day). The function creates a copy of the input data, calculates the expiration time by adding the specified number of days to the current time, and updates the data with the expiration time. Finally, it encodes the data into a JWT token using the secret key and algorithm specified in the application settings.
def create_refresh_token(data: dict, expire_time_in_days: int = 1) -> str:
    """Create a JWT refresh token with an expiration time."""
    to_encode = data.copy()

    # ----------------------------------------------------
    # ! TODO: Change the expiration time to days instead of minutes
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_time_in_days)
    # ----------------------------------------------------

    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


# This function verifies a JWT access token and returns the decoded data if the token is valid. It takes a token as input and attempts to decode it using the secret key and algorithm specified in the application settings. If the token is valid, it returns the decoded data. If the token is invalid or has expired, it raises an HTTPException with a 401 status code and an appropriate error message.
def decode_access_token(token: str) -> dict:
    """Decode a JWT access token and return the decoded data."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
