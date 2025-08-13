import os
from dotenv import load_dotenv
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
    SearchFieldDataType,
    AzureOpenAIModelName,
    AzureOpenAIVectorizer,
    AzureOpenAIVectorizerParameters,
    SemanticConfiguration,
    SemanticSearch,
    SemanticPrioritizedFields,
    SemanticField,
)
from azure.core.credentials import AzureKeyCredential

load_dotenv()

def create_or_update_faq_index(index_name: str) -> None:
    # Prepare clients and configuration from environment variables
    endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
    key = os.getenv("AZURE_SEARCH_KEY")
    openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    openai_api_key = os.getenv("AZURE_OPENAI_API_KEY")
    embedding_deployment = os.getenv("AZURE_OPENAI_EMBEDDING_NAME")

    index_client = SearchIndexClient(endpoint, credential=AzureKeyCredential(key))

    # Define index fields
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchableField(name="question", type=SearchFieldDataType.String, searchable=True),
        SearchableField(name="answer", type=SearchFieldDataType.String, searchable=True),
        SearchField(
            name="vector_question",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=3072,
            vector_search_profile_name="faq-vector-config",
        ),
        SearchField(
            name="vector_answer",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=3072,
            vector_search_profile_name="faq-vector-config",
        ),
    ]

    # Vector search configuration using Azure OpenAI embeddings
    vector_search = VectorSearch(
        profiles=[
            VectorSearchProfile(
                name="faq-vector-config",
                algorithm_configuration_name="faq-algorithms-config",
                vectorizer_name="faq-vectorizer",
            )
        ],
        algorithms=[HnswAlgorithmConfiguration(name="faq-algorithms-config")],
        vectorizers=[
            AzureOpenAIVectorizer(
                vectorizer_name="faq-vectorizer",
                parameters=AzureOpenAIVectorizerParameters(
                    resource_url=openai_endpoint,
                    deployment_name=embedding_deployment,
                    model_name=AzureOpenAIModelName.TEXT_EMBEDDING3_LARGE,
                    api_key=openai_api_key,
                ),
            ),
        ],
    )

    # Semantic configuration
    semantic_config = SemanticConfiguration(
        name="faq-semantic-config",
        prioritized_fields=SemanticPrioritizedFields(
            title_field=SemanticField(field_name="question"),
            content_fields=[SemanticField(field_name="answer")],
        ),
    )
    semantic_search = SemanticSearch(configurations=[semantic_config])

    # Create or update index
    index = SearchIndex(
        name=index_name,
        fields=fields,
        vector_search=vector_search,
        semantic_search=semantic_search,
    )
    index_client.create_or_update_index(index)
