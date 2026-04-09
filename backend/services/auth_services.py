from sqlalchemy.orm import Session
from models.auth_model import User
from schemas.user_schema import UserResponse, UserRegister
from fastapi.responses import JSONResponse
from core.security import hash_password, verify_password, create_access_token
from core.security import decode_access_token
from fastapi import HTTPException

def create_user(db: Session, user: UserRegister) -> UserResponse:
    # Check if a user with the same email already exists in the database
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        # If a user with the same email exists, return a JSON response with an error message and a 400 status code
        return JSONResponse(status_code=400, content={"message": "A user with this email already exists."})
    
    # Create a new User instance with the provided data
    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)  # Hash the password before storing it in the database
    )
    
    # Add the new user to the database session and commit the transaction
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Refresh the instance to get the generated ID and other fields
    
    # Return a UserResponse object containing the user's data (excluding the password)
    return UserResponse.model_validate(new_user)

# This function handles user login by verifying the provided email and password against the stored user data in the database. If the credentials are valid, it would typically generate and return an access token for authenticated sessions. The implementation of token generation is not included in this snippet, but it would involve creating a JWT token with the user's information and signing it with a secret key.
def login_user(db: Session, email: str, password: str):
    # Query the database for a user with the provided email
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password):
        return JSONResponse(status_code=401, content={"message": "Invalid email or password."})
    
    payload = {"id": user.id, "email": user.email, "name": user.name}

    token = create_access_token(payload)
    
    return {"access_token": token, "token_type": "bearer", "user": UserResponse.model_validate(user)}

def get_current_user(db: Session, token: str):
    try:
        # Decode the access token to get the user's information
        payload = decode_access_token(token)
        user_id = payload.get("id")
        
        # Query the database for the user with the extracted user ID
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserResponse.model_validate(user)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail="An error occurred while retrieving the current user.")