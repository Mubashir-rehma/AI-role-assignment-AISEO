Write-Host "Checking for Redis..."
try {
    $redisVersion = redis-cli --version
    Write-Host "Redis found: $redisVersion"
} catch {
    Write-Warning "Redis CLI not found. Please ensure Redis is running."
}

Write-Host "Starting FastAPI Server..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "uvicorn app.main:app --reload"

Write-Host "Starting Celery Worker..."
Start-Process powershell -ArgumentList "-NoExit", "-Command", "celery -A app.worker worker --loglevel=info --pool=solo"

Write-Host "Services launching in new windows..."
Write-Host "Once they are ready, run: python test_job.py 'your topic'"
