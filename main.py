# main.py
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
import asyncio

from crewai import Crew, Process
from agents import financial_analyst
# Avoid name collision with the endpoint by aliasing the Task
from task import analyze_financial_document as analyze_task

app = FastAPI(title="Financial Document Analyzer")


def run_crew(query: str, file_path: str = "data/sample.pdf") -> str:
    """Run the Crew to analyze the uploaded financial document."""
    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_task],
        process=Process.sequential,
    )

    # Pass both query AND pdf_path so tasks can reference it in prompts/tools
    result = financial_crew.kickoff({"query": query, "pdf_path": file_path})
    return str(result)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}


@app.post("/analyze")
async def analyze_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
):
    """
    Analyze a financial document and provide a structured analyst brief.
    """
    # Basic content type guard (still allow if client didn't set header but name looks like pdf)
    filename_lower = (file.filename or "").lower()
    if (file.content_type and file.content_type != "application/pdf") and not filename_lower.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"

    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)

        # Save uploaded file
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")
        with open(file_path, "wb") as f:
            f.write(content)

        # Default/fallback query
        query = (query or "").strip() or "Analyze this financial document for investment insights"

        # Run crew in a thread (Crew is sync; this avoids blocking the event loop)
        response = await asyncio.to_thread(run_crew, query=query, file_path=file_path)

        return {
            "status": "success",
            "query": query,
            "analysis": response,
            "file_processed": file.filename,
        }

    except HTTPException:
        # Re-raise FastAPI HTTP exceptions as-is
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing financial document: {str(e)}")
    finally:
        # Clean up uploaded file
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            # Ignore cleanup errors
            pass


if __name__ == "__main__":
    import uvicorn

    # For local dev; in production run via a proper ASGI server
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
