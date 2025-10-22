from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql.expression import func
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    email = Column(String(200) , unique=True, index=True)
    phone_number = Column(String(15), unique=True, index=True)
    age = Column(Integer)
    city = Column(String(100))
    city_tier = Column(String(50))
    monthly_budget = Column(Float)
    monthly_salary = Column(Float)
    monthly_pension = Column(Float)  
    added_on = Column(DateTime(timezone=True), nullable=True, server_default=func.now())
    updated_on = Column(DateTime(timezone=True), nullable=True, onupdate=func.now())
  
    responses = relationship("UserResponse", back_populates="user")  
    
class Question(Base):
    __tablename__ = 'questions'
    
    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(String(500), nullable=False) #question that users see
    question_type = Column(String(50), nullable=False) #type of question
    options = Column(String(500), nullable=True)
    depends_on_previous = Column(String(100), nullable=True)
    required = Column(Boolean, default=True)
    order_index = Column(Integer, default=0) 
    
    added_on = Column(DateTime(timezone=True), nullable=True, server_default=func.now())
    updated_on = Column(DateTime(timezone=True), nullable=True, onupdate=func.now())
    responses = relationship("UserResponse", back_populates="question")

class UserResponse(Base):
    __tablename__ = 'user_responses'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)  
    question_id = Column(Integer, ForeignKey('questions.id', ondelete='CASCADE'), nullable=False)  
    response_text = Column(String(500), nullable=False)
    added_on = Column(DateTime(timezone=True), nullable=True, server_default=func.now())

    user = relationship("User", back_populates="responses")
    question = relationship("Question", back_populates="responses") 
    