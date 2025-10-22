from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    name: str
    email: EmailStr
    phone_number: str
    age: Optional[int] = None
    city: Optional[str] = None
    city_tier: Optional[str] = None
    monthly_budget: Optional[float] = None
    monthly_salary: Optional[float] = None
    monthly_pension: Optional[float] = None

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Question Schemas
class QuestionBase(BaseModel):
    question_text: str
    question_type: str
    options: Optional[str] = None
    depends_on_previous: Optional[str] = None
    required: bool = True
    order_index: int = 0

class QuestionCreate(QuestionBase):
    pass

class QuestionResponse(QuestionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# User Response Schemas
class UserResponseBase(BaseModel):
    user_id: int
    question_id: int
    response_text: str

class UserResponseCreate(UserResponseBase):
    pass

class UserResponseResponse(UserResponseBase):
    id: int
    created_at: datetime
    question: Optional[QuestionResponse] = None
    
    class Config:
        from_attributes = True

# Questionnaire Schemas
class QuestionnaireSubmission(BaseModel):
    user_data: UserCreate
    responses: Dict[int, str]  # question_id -> response_text

class UserWithResponses(UserResponse):
    responses: List[UserResponseResponse] = []
