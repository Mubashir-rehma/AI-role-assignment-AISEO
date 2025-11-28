from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import SessionLocal, engine, Base
from app import models, schemas
from app.tasks import generate_article_task
import uuid

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI SEO Content Generator")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/jobs", response_model=schemas.Job)
def create_job(job_input: schemas.JobInput, db: Session = Depends(get_db)):
    job_id = str(uuid.uuid4())
    
    # Create DB entry
    db_job = models.JobModel(
        id=job_id,
        status=schemas.JobStatus.PENDING.value,
        input_data=job_input.dict()
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    # Trigger Celery task
    generate_article_task.delay(job_id, job_input.topic)
    
    return map_db_job_to_schema(db_job)

@app.get("/jobs/{job_id}", response_model=schemas.Job)
def get_job(job_id: str, db: Session = Depends(get_db)):
    db_job = db.query(models.JobModel).filter(models.JobModel.id == job_id).first()
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")
    return map_db_job_to_schema(db_job)

def map_db_job_to_schema(db_job):
    return schemas.Job(
        id=db_job.id,
        status=schemas.JobStatus(db_job.status),
        input=schemas.JobInput(**db_job.input_data),
        result=schemas.JobResult(**db_job.result) if db_job.result else None,
        created_at=db_job.created_at,
        updated_at=db_job.updated_at
    )
