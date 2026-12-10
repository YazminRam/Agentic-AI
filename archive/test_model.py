from azure.identity import (
    AzureCliCredential,
    get_bearer_token_provider
)

from openai import OpenAI


# ==========================================
# MODEL CONFIGURATION
# ==========================================

MODEL_ENDPOINT = (
    "https://ashleygaskins-0743.services.ai.azure.com/api/projects/AI-Agentic-Training-proj"
)

MODEL_DEPLOYMENT = "gpt-6.1-sol"


# ==========================================
# AZURE AUTHENTICATION
# ==========================================

credential = AzureCliCredential()

token_provider = get_bearer_token_provider(
    credential,
    "https://ai.azure.com/.default"
)


# ==========================================
# CONNECT DIRECTLY TO MODEL
# ==========================================

client = OpenAI(
    base_url=MODEL_ENDPOINT,
    api_key=token_provider
)


# ==========================================
# TEST MODEL
# ==========================================

try:

    response = client.responses.create(
        model=MODEL_DEPLOYMENT,
        input="Hello! Please confirm you are responding."
    )

    print("\nMODEL RESPONSE:")
    print(response.output_text)

except Exception as error:

    print("\nMODEL TEST FAILED:")
    print(type(error).__name__)
    print(str(error))

finally:
    client.close()
    credential.close()