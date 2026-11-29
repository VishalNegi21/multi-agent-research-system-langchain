import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Load API keys
load_dotenv()

# Import your pipeline
from src.pipelines.pipelines import research_pipeline  

app = FastAPI(title="AI Research System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ResearchRequest(BaseModel):
    topic: str

def extract_text(data):
    """Aggressively extracts clean text from any LangChain output structure."""
    if isinstance(data, str):
        return data
    
    # Handle LangChain AIMessage objects
    if hasattr(data, "content"):
        return data.content
        
    # Handle LangChain AgentExecutor dictionaries
    if isinstance(data, dict):
        # Look for the standard keys LangChain uses for final outputs
        for key in ["output", "text", "result", "content", "report"]:
            if key in data:
                return extract_text(data[key])
        return str(data) 
        
    return str(data)

@app.post("/api/research")
async def generate_report(request: ResearchRequest):
    try:
        pipeline_output = research_pipeline(request.topic)
        
        # Print raw output to your terminal for debugging
        print("\n=== RAW PIPELINE OUTPUT ===")
        print(pipeline_output)
        print("===========================\n")
        
        # Handle the different ways your specific LangChain pipeline might return the data
        if isinstance(pipeline_output, tuple) and len(pipeline_output) == 2:
            final_report = extract_text(pipeline_output[0])
            critic_feedback = extract_text(pipeline_output[1])
            
        elif isinstance(pipeline_output, dict):
            if "report" in pipeline_output and "feedback" in pipeline_output:
                final_report = extract_text(pipeline_output["report"])
                critic_feedback = extract_text(pipeline_output["feedback"])
            else:
                final_report = extract_text(pipeline_output)
                critic_feedback = "No separate critic feedback found in the returned data."
                
        else:
            final_report = extract_text(pipeline_output)
            critic_feedback = "Pipeline returned a single response. No distinct critic output."

        return {
            "status": "success", 
            "report": final_report,
            "feedback": critic_feedback
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))