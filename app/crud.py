from sqlalchemy.orm import Session
from models import User, Question, UserResponse
from schemas import UserCreate, QuestionCreate, UserResponseCreate
from typing import List, Optional

# User CRUD
def create_user(db: Session, user: UserCreate):
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()

# Question CRUD
def create_question(db: Session, question: QuestionCreate):
    db_question = Question(**question.dict())
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

def get_question(db: Session, question_id: int):
    return db.query(Question).filter(Question.id == question_id).first()

def get_questions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Question).order_by(Question.order_index).offset(skip).limit(limit).all()

def get_required_questions(db: Session):
    return db.query(Question).filter(Question.required == True).order_by(Question.order_index).all()

# User Response CRUD
def create_user_response(db: Session, user_response: UserResponseCreate):
    db_response = UserResponse(**user_response.dict())
    db.add(db_response)
    db.commit()
    db.refresh(db_response)
    return db_response

def get_user_responses(db: Session, user_id: int):
    return db.query(UserResponse).filter(UserResponse.user_id == user_id).all()

def get_response_by_user_and_question(db: Session, user_id: int, question_id: int):
    return db.query(UserResponse).filter(
        UserResponse.user_id == user_id, 
        UserResponse.question_id == question_id
    ).first()

def get_user_completed_questions(db: Session, user_id: int):
    return db.query(UserResponse.question_id).filter(UserResponse.user_id == user_id).all() 