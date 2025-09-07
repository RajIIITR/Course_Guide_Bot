import pandas as pd
from pymongo import MongoClient
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import MongoDBAtlasVectorSearch
from langchain_mongodb.vectorstores import MongoDBAtlasVectorSearch as MongoDBAtlasVectorSearchNew
from langchain_mongodb.retrievers.hybrid_search import MongoDBAtlasHybridSearchRetriever
from huggingface_hub import login
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def load_and_setup_data(csv_path: str):
    """
    Load dataset and setup MongoDB - exactly as in original code.
    
    Args:
        csv_path (str): Path to CSV file
    """
    # Load dataset - same as original
    df = pd.read_csv(csv_path)

    # Merge Course Description + Who This Course Is For - same as original
    df["Content"] = (
        df["Course Title"].astype(str) + "\n" +
        df["Course Description"].astype(str) + "\n" +
        df["Who This Course is For"].astype(str)
    )

    # Structure data for MongoDB - same as original
    records = []
    for _, row in df.iterrows():
        lang_ls = row["Released Languages"].split(",")
        lang_ls = [int(lang.strip()) for lang in lang_ls]
        record = {
            "Title": row["Course Title"],
            "Language": lang_ls,
            "Content": row["Content"]
        }
        records.append(record)

    # Connect to MongoDB - same as original
    uri = os.getenv("MONGODB_API_KEY")
    client = MongoClient(uri)
    db = client["courses"]
    candidates = db["course"]

    # Insert records - same as original
    candidates.insert_many(records)
    print("All records inserted into MongoDB!")

    # Create LangChain documents - same as original
    vector_records = []
    for i, row in enumerate(df.iterrows()):
        lang_ls = row[1]["Released Languages"].split(",")
        lang_ls = [int(lang.strip()) for lang in lang_ls]
        record = {
            "title": row[1]["Course Title"],
            "language": lang_ls,
            "index": i+1
        }
        vector_records.append(Document(
            page_content=row[1]["Content"], metadata=record
        ))

    # Setup HuggingFace - same as original
    HF_SECRET = os.getenv("HUGGINGFACE_API_KEY")
    login(HF_SECRET)

    embeddings = HuggingFaceEmbeddings(model_name="google/embeddinggemma-300m")

    # Setup vector store - same as original
    MongoDBAtlasVectorSearch.from_documents(
        documents=vector_records,
        embedding=embeddings,
        collection=db["vector-search"],
        index_name="vector-index",
    )
    
    print("Vector store setup completed!")


def get_mongodb_connection():
    """
    Get MongoDB connection exactly as in original code.
    
    Returns:
        Tuple: (client, db, candidates)
    """
    uri = os.getenv("MONGODB_API_KEY")
    client = MongoClient(uri)
    db = client["courses"]
    candidates = db["course"]
    return client, db, candidates


def get_embeddings():
    """
    Get embeddings exactly as in original code.
    
    Returns:
        HuggingFaceEmbeddings: Embeddings instance
    """
    HF_SECRET = os.getenv("HUGGINGFACE_API_KEY")
    login(HF_SECRET)
    return HuggingFaceEmbeddings(model_name="google/embeddinggemma-300m")


def get_vector_store():
    """
    Get vector store exactly as in original code.
    
    Returns:
        MongoDBAtlasVectorSearch: Vector store instance
    """
    uri = os.getenv("MONGODB_API_KEY")
    embeddings = get_embeddings()
    
    vector_store = MongoDBAtlasVectorSearchNew.from_connection_string(
        connection_string=uri,
        namespace="courses.vector-search",
        text_key="text",
        embedding=embeddings,
    )
    return vector_store


def create_hybrid_retriever(vector_store, top_k: int, pre_filter: Dict[str, Any]):
    """
    Create hybrid retriever exactly as in original code.
    
    Args:
        vector_store: Vector store instance
        top_k (int): Number of top results
        pre_filter (Dict[str, Any]): Filter conditions
        
    Returns:
        MongoDBAtlasHybridSearchRetriever: Configured retriever
    """
    retriever = MongoDBAtlasHybridSearchRetriever(
        vectorstore=vector_store,
        search_index_name="hybrid-index",
        top_k=top_k,
        fulltext_penalty=70,
        vector_penalty=30,
        pre_filter=pre_filter
    )
    return retriever