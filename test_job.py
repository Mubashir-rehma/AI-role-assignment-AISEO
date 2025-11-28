import requests
import time
import sys
import json

BASE_URL = "http://localhost:8000"

def submit_job(topic):
    print(f"Submitting job for topic: '{topic}'...")
    response = requests.post(f"{BASE_URL}/jobs", json={"topic": topic})
    if response.status_code != 200:
        print(f"Error submitting job: {response.text}")
        return None
    data = response.json()
    print(f"Job submitted! ID: {data['id']}")
    return data['id']

def check_status(job_id):
    while True:
        response = requests.get(f"{BASE_URL}/jobs/{job_id}")
        if response.status_code != 200:
            print(f"Error checking status: {response.text}")
            break
        
        data = response.json()
        status = data['status']
        print(f"Status: {status}")
        
        if status in ["completed", "failed"]:
            return data
        
        time.sleep(2)

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_job.py <topic>")
        sys.exit(1)
    
    topic = " ".join(sys.argv[1:])
    job_id = submit_job(topic)
    
    if job_id:
        result = check_status(job_id)
        if result and result.get("result"):
            print("\nJob Completed!")
            print("-" * 50)
            print(json.dumps(result["result"], indent=2))
            print("-" * 50)
            
            # Save to file
            filename = f"output_{job_id}.json"
            with open(filename, "w") as f:
                json.dump(result, f, indent=2)
            print(f"Full result saved to {filename}")
        else:
            print("Job failed or returned no result.")

if __name__ == "__main__":
    main()
