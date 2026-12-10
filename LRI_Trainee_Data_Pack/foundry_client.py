# ==========================================
# LRI FOUNDRY CLIENT
# Shared connection configuration
# ==========================================

import os

from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ENDPOINT = (
    "https://ashleygaskins-0743.services.ai.azure.com"
    "/api/projects/AI-Agentic-Training-proj"
)

AGENT_NAME = "LRI-Helpdesk-Triage-Agent"

MODEL_DEPLOYMENT = "gpt-6.1-sol"


# ==========================================
# CREATE PROJECT CLIENT
# ==========================================

def create_project_client(credential):

    return AIProjectClient(
        endpoint=PROJECT_ENDPOINT,
        credential=credential,
        allow_preview=True
    )


# ==========================================
# GET EXISTING AGENT CLIENT
# ==========================================

def get_agent_client(project_client):

    return project_client.get_openai_client(
        agent_name=AGENT_NAME
    )


# ==========================================
# GET MODEL CLIENT
# ==========================================

def get_model_client(project_client):

    return project_client.get_openai_client()