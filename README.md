# AI SEO Content Generator

Backend service for generating SEO-optimized articles using an agentic approach.

## Features
- **Agentic Workflow**: Analyzes SERP data to inform content generation.
- **Job Queue**: Uses Celery + Redis for background processing.
- **SEO Optimization**: Generates metadata, keyword analysis, and structured HTML.
- **Mock Mode**: Runs without external API keys by default for testing.

## Setup

1.  **Prerequisites**: Python 3.9+, Docker (for Redis).
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure Environment Variables**:
    - Copy `.env.example` to `.env`:
      ```bash
      cp .env.example .env
      ```
    - Edit `.env` and add your API keys:
      ```
      OPENAI_API_KEY=your_openai_api_key_here
      SERP_API_KEY=your_serp_api_key_here
      ```
    - **Note**: You can leave the keys empty to run in mock mode for testing.
4.  **Start Redis**:
    ```bash
    docker-compose up -d
    ```

## Running the Application

1.  **Start the API Server**:
    ```bash
    uvicorn app.main:app --reload
    ```
2.  **Start the Celery Worker** (in a new terminal):
    ```bash
    celery -A app.worker worker --loglevel=info --pool=solo
    ```
    *Note: `--pool=solo` is recommended for Windows.*

## Testing

### Option 1: CLI Script
Run the included test script:
```bash
python test_job.py "best productivity tools"
```

### Option 2: Swagger UI
Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser.

## Project Structure
- `app/main.py`: API Entry point.
- `app/tasks.py`: Celery task logic.
- `app/services/`: Core logic (SERP, Agent).
- `app/models.py`: Database models.
