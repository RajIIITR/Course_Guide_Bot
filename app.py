from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import local modules
from src.helper import LANGUAGE_NAME_TO_CODE, format_docs
from src.prompt import EXTRACTION_PROMPT, RAG_PROMPT
from src.models import CourseInfo
from src.store import get_mongodb_connection, get_vector_store, create_hybrid_retriever
from langchain_google_genai import ChatGoogleGenerativeAI

# Initialize FastAPI app
app = FastAPI(
    title="Course Recommendation API",
    description="Simple AI-powered course recommendation system",
    version="1.0.0"
)

# Request/Response models
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str

# Initialize global components
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
structured_llm = llm.with_structured_output(CourseInfo)


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Course Recommendation API is running"}


@app.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Main endpoint: Takes user query and returns AI-generated course recommendations.
    Follows the exact same logic as the original code.
    """
    try:
        query = request.query
        
        # Extract structured information (same as original)
        result = structured_llm.invoke(EXTRACTION_PROMPT + "\n\nQUERY:" + query)
        
        # Convert language names to codes (same logic as original)
        lang_to_search = []
        if result.course_released_languages:
            lang_to_search = [LANGUAGE_NAME_TO_CODE[lang.lower()] for lang in result.course_released_languages]
        
        # Get MongoDB connection and filter by language if needed (same as original)
        if result.course_released_languages:
            client, db, candidates = get_mongodb_connection()
            language_related = list(candidates.find({"Language": {"$in": lang_to_search}}))
            contents = [lang["Content"] for lang in language_related]
        
        # Setup retriever with same logic as original
        vector_store = get_vector_store()
        
        # Determine top_k same as original
        top_k = 1
        if result.course_title:
            top_k = 1
        elif result.about_course or result.who_this_course_is_for:
            top_k = 10
        
        # Create pre_filter same as original
        pre_filter = {"language": {"$in": lang_to_search}} if len(lang_to_search) != 0 else {}
        
        # Create retriever with same parameters as original
        retriever = create_hybrid_retriever(vector_store, top_k, pre_filter)
        
        # Get documents same as original
        documents = retriever.invoke(query)
        
        # Format context same as original
        context = format_docs(documents)
        
        # Generate response same as original
        response = llm.invoke(RAG_PROMPT + "\n\nCONTEXT: " + context + "\n\nQUERY: " + query)
        
        return QueryResponse(answer=response.content)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)