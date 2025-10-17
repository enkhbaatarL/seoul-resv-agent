from openai import AzureOpenAI
from config.settings import settings

def get_chat_client() -> AzureOpenAI:
    return AzureOpenAI(
        api_key=settings.aoai_api_key,
        api_version="2024-08-01-preview",
        azure_endpoint=str(settings.aoai_endpoint),
    )

def chat_model(prefer_mini: bool = True) -> str:
    return settings.aoai_deploy_gpt4o_mini if prefer_mini else settings.aoai_deploy_gpt4o

def embedding_model_name(size: str = "large") -> str:
    if size == "small": return settings.aoai_deploy_embed_3_small
    if size == "ada":   return settings.aoai_deploy_embed_ada
    return settings.aoai_deploy_embed_3_large
