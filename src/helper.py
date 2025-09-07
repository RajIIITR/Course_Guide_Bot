import pandas as pd
from typing import List, Dict, Any
from langchain_core.documents import Document
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Exact same language mappings as original code
LANGUAGE_CODES = {
    6: "Hindi",
    7: "Kannada", 
    11: "Malayalam",
    20: "Tamil",
    21: "Telugu",
    24: "English"
}

LANGUAGE_NAME_TO_CODE = {
    "hindi": 6,
    "kannada": 7,
    "malayalam": 11,
    "tamil": 20,
    "telugu": 21,
    "english": 24
}


def load_and_prepare_data(file_path: str) -> pd.DataFrame:
    """
    Load dataset and prepare content exactly as in original code.
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        pd.DataFrame: DataFrame with prepared Content column
    """
    # Load dataset - same as original
    df = pd.read_csv(file_path)

    # Merge Course Description + Who This Course Is For - same as original
    df["Content"] = (
        df["Course Title"].astype(str) + "\n" +
        df["Course Description"].astype(str) + "\n" +
        df["Who This Course is For"].astype(str)
    )
    
    return df


def create_mongo_records(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Structure data for MongoDB exactly as in original code.
    
    Args:
        df (pd.DataFrame): Course dataframe
        
    Returns:
        List[Dict[str, Any]]: Records ready for MongoDB insertion
    """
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
    
    return records


def create_langchain_documents(df: pd.DataFrame) -> List[Document]:
    """
    Create LangChain documents exactly as in original code.
    
    Args:
        df (pd.DataFrame): Course dataframe
        
    Returns:
        List[Document]: List of Document objects for vector store
    """
    records = []
    for i, row in enumerate(df.iterrows()):
        lang_ls = row[1]["Released Languages"].split(",")
        lang_ls = [int(lang.strip()) for lang in lang_ls]
        record = {
            "title": row[1]["Course Title"],
            "language": lang_ls,
            "index": i+1
        }
        records.append(Document(
            page_content=row[1]["Content"], metadata=record
        ))
    
    return records


def format_docs(docs):
    """
    Format documents function exactly as in original code.
    
    Args:
        docs: List of documents
        
    Returns:
        str: Formatted document string
    """
    return "\n\n".join(doc.page_content for doc in docs)


def get_hf_token() -> str:
    """
    Get HuggingFace token from environment.
    
    Returns:
        str: HuggingFace API token
    """
    return os.getenv("HUGGINGFACE_API_KEY")


def get_mongodb_uri() -> str:
    """
    Get MongoDB URI from environment.
    
    Returns:
        str: MongoDB connection URI
    """
    return os.getenv("MONGODB_API_KEY")