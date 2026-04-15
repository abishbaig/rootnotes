from pydantic import BaseModel, Field, ValidationInfo, field_validator, EmailStr, Field


# Define Pydantic models for request validation
class UserBase(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)  # Ensure password has a minimum length of 8 characters

class UserLogin(UserBase):
    pass

# Model for creating a new user, includes confirm_password for validation
class UserRegister(UserBase):
    name: str = Field(..., min_length=2, max_length=255)  # Ensure name is not empty and has a reasonable max length
    confirm_password: str = Field(..., min_length=8, max_length=128)  # Ensure confirm_password has the same constraints as password

    # Add a custom validation method to ensure that password and confirm_password match  
    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info: ValidationInfo):
        if v != info.data.get('password'):
            raise ValueError('Passwords do not match')
        return v

# Response model for returning user data, excludes password for security reasons
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    name: str

    class Config:
        from_attributes = True

class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=1)  # Ensure refresh token is provided and not empty