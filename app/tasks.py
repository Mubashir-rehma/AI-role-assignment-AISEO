from app.worker import celery_app
from app.db import SessionLocal
from app import models, schemas
from app.services import serp, agent, seo
import traceback
from datetime import datetime
import json

@celery_app.task(name="generate_article")
def generate_article_task(job_id: str, topic: str):
    db = SessionLocal()
    logs = []
    
    def update_job_logs(message: str):
        logs.append(f"{datetime.utcnow().isoformat()}: {message}")
        # Update job in DB
        current_job = db.query(models.JobModel).filter(models.JobModel.id == job_id).first()
        if current_job:
            # Preserve existing result data if any, or init new dict
            current_result = current_job.result or {}
            if isinstance(current_result, str): # Handle case where it might be a string (unlikely with JSON type but possible)
                 current_result = json.loads(current_result)
            
            current_result["logs"] = logs
            current_job.result = current_result
            db.commit()
            print(message)

    try:
        # 1. Update status to RUNNING
        job = db.query(models.JobModel).filter(models.JobModel.id == job_id).first()
        if not job:
            return
        job.status = schemas.JobStatus.RUNNING.value
        db.commit()
        update_job_logs("Job started. Status set to RUNNING.")

        # 2. SERP Analysis
        update_job_logs(f"Starting SERP Analysis for topic: {topic}...")
        serp_results = serp.analyze_serp(topic)
        update_job_logs(f"SERP Analysis completed. Found {len(serp_results)} results.")

        # 3. Content Generation
        update_job_logs("Starting Content Generation with AI Agent...")
        article_data = agent.generate_content(topic, serp_results)
        # Add SERP data to output
        article_data["serp_data"] = [r.dict() for r in serp_results]
        update_job_logs("Content Generation completed.")

        # 4. SEO Validation & Refinement
        update_job_logs("Starting SEO Validation...")
        article_data = seo.validate_and_refine(article_data)
        update_job_logs(f"SEO Validation completed. Score: {article_data.get('quality_score', 'N/A')}")

        # 5. Update status to COMPLETED
        job = db.query(models.JobModel).filter(models.JobModel.id == job_id).first()
        
        # Merge logs into final article_data
        article_data["logs"] = logs
        
        job.result = article_data
        job.status = schemas.JobStatus.COMPLETED.value
        db.commit()
        update_job_logs("Job completed successfully.")

    except Exception as e:
        # Handle failure
        db.rollback()
        update_job_logs(f"Job Failed: {str(e)}")
        job = db.query(models.JobModel).filter(models.JobModel.id == job_id).first()
        if job:
            job.status = schemas.JobStatus.FAILED.value
            job.result = {"error": str(e), "traceback": traceback.format_exc(), "logs": logs}
            db.commit()
    finally:
        db.close()
