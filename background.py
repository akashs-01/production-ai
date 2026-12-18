from fastapi import FastAPI, BackgroundTasks
import time
import uvicorn

app = FastAPI(
    title="Background Tasks API",  
)

def save_log(message: str):
    with open(
        "chat_logs.txt",
        "a",
        encoding="utf-8"
    ) as log_file:
        log_file.write(f"{message}\n")

def generate_ai_report(topic: str):
    time.sleep(5)
    report = f"""
AI Report on {topic}:
END"""
    with open(
        "report.txt",
        "w",
        encoding="utf-8"
    ) as report_file:
        report_file.write(report)
    print("Report generation completed.")

@app.post("/generate-report")
async def generate_report(topic: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(generate_ai_report, topic)
    return {"message": "Report generation started in the background.",
            "topic": topic}

if __name__ == "__main__":
    uvicorn.run(
        "background:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )