# Course Recommendation System

An AI-powered course recommendation system that provides personalized course suggestions based on user queries. The system supports multilingual queries and uses hybrid search (vector + keyword) to find the most relevant courses.

## 🚀 Features

- **Multilingual Support**: Supports Hindi, Tamil, Telugu, Kannada, Malayalam, and English
- **Intelligent Query Processing**: Extracts structured information from natural language queries
- **Hybrid Search**: Combines vector similarity and keyword search for better results
- **Language Filtering**: Automatically filters courses based on user's language preferences
- **RESTful API**: Simple FastAPI endpoint for easy integration

## 🏗️ System Architecture

### Core Components

1. **Information Extraction**: Uses Google Gemini LLM to extract structured course information from user queries
2. **Vector Search**: HuggingFace embeddings with MongoDB Atlas Vector Search for semantic similarity
3. **Hybrid Retrieval**: Combines vector search with full-text search for optimal results
4. **Response Generation**: RAG (Retrieval Augmented Generation) pipeline for contextual answers

### Data Flow

```
User Query → Information Extraction → Language Processing → Database Search → Context Formatting → AI Response
```

## 📁 Project Structure

```
├── app.py                 # FastAPI application
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── src/
│   ├── helper.py         # Utility functions
│   ├── prompt.py         # LLM prompt templates
│   ├── store.py          # MongoDB operations
│   └── models.py         # Pydantic data models
└── README.md             # This file
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.10
- MongoDB Atlas account
- Google AI API key
- HuggingFace API key
- Course dataset in CSV format

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the root directory:

```env
GOOGLE_API_KEY=your_google_ai_api_key_here
HUGGINGFACE_API_KEY=your_huggingface_api_key_here
MONGODB_API_KEY=your mongodb database url here
```

### 3. Prepare Your Dataset

Ensure your CSV file has these columns:
- `Course Title`
- `Course Description`
- `Who This Course is For`
- `Released Languages` (comma-separated language codes: 6=Hindi, 7=Kannada, 11=Malayalam, 20=Tamil, 21=Telugu, 24=English)

### 4. Database Setup (One-time)

```python
# Run this once to setup your database
python -c "from src.store import load_and_setup_data; load_and_setup_data('path/to/your/course.csv')"
```

This will:
- Load course data from CSV
- Create MongoDB collections (`course` and `vector-search`)
- Generate vector embeddings using HuggingFace
- Setup MongoDB Atlas Vector Search indexes

### 5. Start the API Server

```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`


### Example Queries

- `"Tell me about honey bee farming course"`
- `"I am a high school student, suggest some courses in Hindi"`
- `"I want to learn how to start a poultry farm"`
- `"Do you have any courses in Tamil?"`
- `"I am a recent high school graduate, are there any opportunities for me?"`

## 🧠 Technical Approach

### 1. Query Processing Pipeline

```python
# Extract structured information from natural language
user_query → Gemini LLM → CourseInfo {
    course_title: str,
    about_course: str, 
    course_released_languages: List[str],
    who_this_course_is_for: str
}
```

### 2. Hybrid Search Strategy

```python
# Combine vector similarity + keyword search
vector_penalty: 30%  # Semantic similarity / vector search
fulltext_penalty: 70%  # Keyword matching
```

### 4. Dynamic Result Sizing

- **Specific course title query**: top_k = 1
- **General course description/audience query**: top_k = 10
- **Default**: top_k = 1

### 5. Response Generation

Uses RAG (Retrieval Augmented Generation) with context-aware prompting:
- Retrieves relevant course documents
- Formats as context for LLM
- Generates response in the same language as user query
- Provides only information from the knowledge base

## 🎯 Key Design Decisions

### 1. **Modular Architecture**
- Separated concerns into distinct modules
- Easy to maintain and extend
- Clear separation between data processing, storage, and API

### 2. **Language-aware Processing**
- Automatic language detection and filtering
- Response generated in user's preferred language
- Support for multiple Indian languages

### 3. **Hybrid Search Approach**
- Combines semantic understanding (vectors) with exact keyword matching
- Better recall and precision than either method alone
- Configurable penalty weights for fine-tuning


## 🔍 Language Support

| Language | Code |
|----------|------|
| English  | 24   |
| Hindi    | 6    | 
| Tamil    | 20   |
| Telugu   | 21   | 
| Kannada  | 7    | 
| Malayalam| 11   | 


## 📊 Performance Considerations

- **Vector Search**: Uses efficient MongoDB Atlas Vector Search with optimized indexes
- **Embedding Model**: Lightweight `embeddinggemma-300m` for fast inference
- **Caching**: MongoDB connection pooling for reduced latency
- **Batch Processing**: Efficient document retrieval and formatting

## 🛡️ Security

- Environment variables are stored in .env file

## Future Enhancements

- [ ] Use Asyncio library to reduce latency.

---

**Built with ❤️ using FastAPI, LangChain, MongoDB Atlas, and Google AI**