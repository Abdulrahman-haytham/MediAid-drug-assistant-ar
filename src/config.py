from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FOLDER = str(BASE_DIR / "data")
DB_FAISS_PATH = str(BASE_DIR / "vectorstore" / "db_faiss")

# Environment variable names
GROQ_API_KEY_ENV_VAR = "GROQ_API_KEY"

# Embeddings
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L12-v2"

# Backward-compatible alias used in older files
EMBEDDING_MODEL_NAME = EMBEDDING_MODEL

# Indexing / chunking
CHUNK_SIZE = 1500
CHUNK_OVERLAP = 200
INDEX_BATCH_SIZE = 2000

# Retriever params
BM25_K = 10
FAISS_K = 10
RETRIEVER_WEIGHTS = [0.4, 0.6]
RERANK_TOP_N = 3
CLI_RETRIEVER_K = 5

# App LLM params
APP_GROQ_MODEL_NAME = "llama-3.3-70b-versatile"
APP_LLM_TEMPERATURE = 0.1
APP_LLM_MAX_TOKENS = 1024

# CLI test script LLM params
CLI_GROQ_MODEL_NAME = "llama-3.1-70b-versatile"
CLI_LLM_TEMPERATURE = 0.1
CLI_LLM_MAX_TOKENS = 512

# Evaluation LLM params
EVAL_JUDGE_MODEL_NAME = "llama-3.1-70b-versatile"
EVAL_MAIN_MODEL_NAME = "llama-3.1-8b-instant"
EVAL_LLM_TEMPERATURE = 0.0
EVAL_LLM_MAX_TOKENS = 512

# Connectivity test params
NETWORK_TEST_URL = "https://www.google.com"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
NETWORK_TEST_TIMEOUT_SECONDS = 5
GROQ_TEST_TIMEOUT_SECONDS = 10

