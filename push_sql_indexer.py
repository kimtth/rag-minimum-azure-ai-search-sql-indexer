import os
import time
import uuid
import pyodbc
from dotenv import load_dotenv
from azure.search.documents import SearchClient
from openai import AzureOpenAI
from azure.core.credentials import AzureKeyCredential
from aisearch_faq_index import create_or_update_faq_index

load_dotenv()

version_tag = 'sql'
AZURE_SEARCH_INDEX_NAME = f'{os.getenv("AZURE_SEARCH_INDEX_NAME")}-push-{version_tag}'

# Create or update index
create_or_update_faq_index(AZURE_SEARCH_INDEX_NAME)

# Generate embeddings and upload docs
openai_client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

docs = []
conn = pyodbc.connect(os.getenv("AZURE_SQL_CONNECTION_STRING_ODBC"))
cursor = conn.cursor()
try:
    cursor.execute("SELECT * FROM CopilotFAQ")
    for rec in cursor:
        if not rec.question:
            continue
        docs.append({
            "id": str(uuid.uuid4()),
            "question": rec.question,
            "answer": rec.answer or "",
            "vector_question": openai_client.embeddings.create(
                input=rec.question, model=os.getenv("AZURE_OPENAI_EMBEDDING_NAME")
            ).data[0].embedding,
            "vector_answer": openai_client.embeddings.create(
                input=rec.answer or "", model=os.getenv("AZURE_OPENAI_EMBEDDING_NAME")
            ).data[0].embedding,
        })
finally:
    cursor.close()
    conn.close()

SearchClient(
    os.getenv("AZURE_SEARCH_ENDPOINT"),
    AZURE_SEARCH_INDEX_NAME,
    AzureKeyCredential(os.getenv("AZURE_SEARCH_KEY")),
).merge_or_upload_documents(docs)
print(f"Indexed {len(docs)} documents.")