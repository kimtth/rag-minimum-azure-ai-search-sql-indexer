import os
from dotenv import load_dotenv
from azure.search.documents.indexes import SearchIndexerClient
from azure.search.documents.indexes.models import (
    InputFieldMappingEntry,
    OutputFieldMappingEntry,
    FieldMapping,
    AzureOpenAIEmbeddingSkill,
    AzureOpenAIModelName,
    SearchIndexerSkillset,
    SearchIndexer,
    IndexingParameters,
    SearchIndexerDataSourceType,
    SearchIndexerDataContainer,
    SearchIndexerDataSourceConnection,
)
from azure.core.credentials import AzureKeyCredential
from aisearch_faq_index import create_or_update_faq_index

load_dotenv()

version_tag = 'sql'

AZURE_SEARCH_ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT")
AZURE_SEARCH_KEY = os.getenv("AZURE_SEARCH_KEY")
AZURE_SEARCH_INDEX_NAME = f'{os.getenv("AZURE_SEARCH_INDEX_NAME")}-pull-{version_tag}'
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_EMBEDDING_NAME = os.getenv("AZURE_OPENAI_EMBEDDING_NAME")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "")

# Azure SQL Database environment variables
AZURE_SQL_CONNECTION_STRING = os.getenv("AZURE_SQL_CONNECTION_STRING")
AZURE_SQL_TABLE_NAME = "CopilotFAQ"
AZURE_SQL_QUERY = "SELECT * FROM CopilotFAQ"

data_source_name = f"faq-sql-ds-{version_tag}"
skillset_name = f"faq-ss-{version_tag}"
indexer_name = f"faq-idxr-{version_tag}"

credential = AzureKeyCredential(AZURE_SEARCH_KEY)

# Create or update the Azure AI Search index (shared logic)
create_or_update_faq_index(AZURE_SEARCH_INDEX_NAME)

# Create or update the data source (Azure SQL Database)
indexer_client = SearchIndexerClient(endpoint=AZURE_SEARCH_ENDPOINT, credential=credential)

# When a custom query is provided, use it; otherwise use the table directly
container = (
    SearchIndexerDataContainer(name=AZURE_SQL_TABLE_NAME, query=AZURE_SQL_QUERY)
    if AZURE_SQL_QUERY
    else SearchIndexerDataContainer(name=AZURE_SQL_TABLE_NAME)
)
data_source_connection = SearchIndexerDataSourceConnection(
    name=data_source_name,
    type=SearchIndexerDataSourceType.AZURE_SQL,
    connection_string=AZURE_SQL_CONNECTION_STRING,
    container=container
)
data_source = indexer_client.create_or_update_data_source_connection(data_source_connection)
print(f"Data source '{data_source.name}' created or updated")

# ------------------------------------------------------------------------------
# Create the skillset to generate embeddings with Azure OpenAI

embedding_skill = AzureOpenAIEmbeddingSkill(
    description="Generate embedding for question via Azure OpenAI",
    resource_url=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
    deployment_name=AZURE_OPENAI_EMBEDDING_NAME,
    model_name=AzureOpenAIModelName.TEXT_EMBEDDING3_LARGE,
    dimensions=3072,
    inputs=[InputFieldMappingEntry(name="text", source="/document/question")],
    outputs=[OutputFieldMappingEntry(name="embedding", target_name="emb_vector")],
)

embedding_answer_skill = AzureOpenAIEmbeddingSkill(
    description="Generate embedding for answer via Azure OpenAI",
    resource_url=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
    deployment_name=AZURE_OPENAI_EMBEDDING_NAME,
    model_name=AzureOpenAIModelName.TEXT_EMBEDDING3_LARGE,
    dimensions=3072,
    inputs=[InputFieldMappingEntry(name="text", source="/document/answer")],
    outputs=[OutputFieldMappingEntry(name="embedding", target_name="emb_answer_vector")],
)

skills = [embedding_skill, embedding_answer_skill]
skillset = SearchIndexerSkillset(
    name=skillset_name,
    description="Skillset to generate embeddings",
    skills=skills,
)
indexer_client.create_or_update_skillset(skillset)
print(f"{skillset.name} created")

# ------------------------------------------------------------------------------
# Create or update the indexer (pull from SQL and map skill outputs to index fields)

indexer_parameters = IndexingParameters()

indexer = SearchIndexer(
    name=indexer_name,
    description="Indexer to pull from SQL, run skills, and index documents",
    skillset_name=skillset_name,
    target_index_name=AZURE_SEARCH_INDEX_NAME,
    data_source_name=data_source.name,
    parameters=indexer_parameters,
    # Field mappings (can be omitted if column names match the index field names)
    field_mappings=[
        FieldMapping(
            # Important: Do not use '/document' prefix for source field names in field_mappings
            source_field_name="question",
            target_field_name="question",
        ),
        FieldMapping(
            source_field_name="answer",
            target_field_name="answer",
        ),
    ],
    # Map skill outputs to index vector fields
    output_field_mappings=[
        FieldMapping(
            # In output_field_mappings, source_field_name must start with '/document'
            source_field_name="/document/emb_vector/*",
            target_field_name="vector_question",
        ),
        FieldMapping(
            source_field_name="/document/emb_answer_vector/*",
            target_field_name="vector_answer",
        ),
    ],
)

indexer_result = indexer_client.create_or_update_indexer(indexer)
print(f"Indexer '{indexer_result.name}' created or updated")