from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import crud, models, schemas
from database import SessionLocal, engine, get_db

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Questionnaire API",
    description="A comprehensive questionnaire system with user management",
    version="1.0.0"
)

# User Endpoints
@app.post("/users/", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=400, 
            detail="Email already registered"
        )
    return crud.create_user(db=db, user=user)

@app.get("/users/", response_model=List[schemas.UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = crud.get_users(db, skip=skip, limit=limit)
    return users

@app.get("/users/{user_id}", response_model=schemas.UserWithResponses)
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user responses with question details
    responses = crud.get_user_responses(db, user_id=user_id)
    user_data = schemas.UserResponse.from_orm(db_user)
    
    return schemas.UserWithResponses(
        **user_data.dict(),
        responses=responses
    )

# Question Endpoints
@app.post("/questions/", response_model=schemas.QuestionResponse)
def create_question(question: schemas.QuestionCreate, db: Session = Depends(get_db)):
    return crud.create_question(db=db, question=question)

@app.get("/questions/", response_model=List[schemas.QuestionResponse])
def read_questions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    questions = crud.get_questions(db, skip=skip, limit=limit)
    return questions

@app.get("/questions/required", response_model=List[schemas.QuestionResponse])
def read_required_questions(db: Session = Depends(get_db)):
    return crud.get_required_questions(db)

# User Response Endpoints
@app.post("/responses/", response_model=schemas.UserResponseResponse)
def create_response(response: schemas.UserResponseCreate, db: Session = Depends(get_db)):
    # Check if user exists
    user = crud.get_user(db, response.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if question exists
    question = crud.get_question(db, response.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Check if response already exists for this user and question
    existing_response = crud.get_response_by_user_and_question(
        db, response.user_id, response.question_id
    )
    if existing_response:
        raise HTTPException(
            status_code=400, 
            detail="Response already exists for this question"
        )
    
    return crud.create_user_response(db=db, user_response=response)

@app.get("/users/{user_id}/responses", response_model=List[schemas.UserResponseResponse])
def read_user_responses(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return crud.get_user_responses(db, user_id=user_id)

# Questionnaire Endpoints
@app.post("/questionnaire/submit")
def submit_questionnaire(
    submission: schemas.QuestionnaireSubmission, 
    db: Session = Depends(get_db)
):
    """
    Submit a complete questionnaire with user data and responses
    """
    try:
        # Create user
        user = crud.create_user(db=db, user=submission.user_data)
        
        # Create responses
        responses = []
        for question_id, response_text in submission.responses.items():
            response_data = schemas.UserResponseCreate(
                user_id=user.id,
                question_id=question_id,
                response_text=response_text
            )
            response = crud.create_user_response(db=db, user_response=response_data)
            responses.append(response)
        
        return {
            "message": "Questionnaire submitted successfully",
            "user_id": user.id,
            "total_responses": len(responses)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error submitting questionnaire: {str(e)}"
        )

@app.get("/questionnaire/progress/{user_id}")
def get_questionnaire_progress(user_id: int, db: Session = Depends(get_db)):
    """
    Get questionnaire completion progress for a user
    """
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    completed_questions = crud.get_user_completed_questions(db, user_id)
    total_required_questions = crud.get_required_questions(db)
    
    completed_ids = [cq[0] for cq in completed_questions]
    
    return {
        "user_id": user_id,
        "completed_questions": len(completed_questions),
        "total_required_questions": len(total_required_questions),
        "completion_percentage": round(
            (len(completed_questions) / len(total_required_questions)) * 100, 2
        ) if total_required_questions else 0,
        "completed_question_ids": completed_ids
    }

# Health check
@app.get("/")
def read_root():
    return {"message": "Questionnaire API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}