import os
from pydantic import BaseModel

# FastAPI Secrets
SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-jwt-key-replace-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Active Directory (LDAP) Settings
AD_SERVER = os.getenv("AD_SERVER", "ldap://localhost:389") # Change to your AD IP
AD_DOMAIN = os.getenv("AD_DOMAIN", "YOURDOMAIN.LOCAL")

# Local Admin Account
LOCAL_ADMIN_USERNAME = os.getenv("LOCAL_ADMIN_USERNAME", "isha.pareek")
LOCAL_ADMIN_PASSWORD = os.getenv("LOCAL_ADMIN_PASSWORD", "Isha@1510")

# LLM / NVIDIA DGX Spark Settings
# By default we connect to the DGX assuming it runs an OpenAI-compatible endpoint (like vLLM)
# If OPENAI_API_KEY is dummy, vLLM will usually accept it.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "dummy-key-for-local-vllm")
OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "http://localhost:8000/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "kimi-k2.5-thinking") # Or whatever is running on DGX

# Mock demo flag
MOCK_DEMO_MODE = os.getenv("MOCK_DEMO_MODE", "true").lower() == "true"
