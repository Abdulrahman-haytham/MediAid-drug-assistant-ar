import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

try:
    from langchain.chains import create_history_aware_retriever, create_retrieval_chain
    from langchain.chains.combine_documents import create_stuff_documents_chain
except ModuleNotFoundError:
    from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
    from langchain_classic.chains.combine_documents import create_stuff_documents_chain

try:
    from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
except ModuleNotFoundError:
    from langchain_classic.prompts import ChatPromptTemplate, MessagesPlaceholder

from src.config import (
    APP_GROQ_MODEL_NAME,
    APP_LLM_MAX_TOKENS,
    APP_LLM_TEMPERATURE,
    EVAL_JUDGE_MODEL_NAME,
    EVAL_LLM_MAX_TOKENS,
    EVAL_LLM_TEMPERATURE,
    EVAL_MAIN_MODEL_NAME,
    GROQ_API_KEY_ENV_VAR,
)


load_dotenv()


GREETINGS = ["مرحبا", "أهلا", "السلام عليكم", "هاي", "hello", "hi"]
WHO_ARE_YOU = ["من أنت", "من انت", "عرف عن نفسك", "who are you"]
BOT_INTRO = (
    "أنا مساعد طبي يعتمد على قاعدة المعرفة المحلية للإجابة على الأسئلة الطبية "
    "بناءً على المستندات المتاحة لدي."
)

CONTEXTUALIZE_Q_SYSTEM_PROMPT = """
Given the chat history and the latest user question, rewrite the question so it is standalone.
Preserve all medical details, drug names, doses, conditions, and technical terms.
Do not answer the question.
"""

QA_SYSTEM_PROMPT = """
You are an expert Medical AI Consultant.
Answer strictly from the provided context.
If the answer is not in the context, say so clearly and advise consulting a doctor.
Answer in Arabic, while keeping drug names and technical terms in English/Arabic where helpful.

Context:
{context}
"""


def get_smalltalk_reply(user_prompt: str) -> str | None:
    lowered = (user_prompt or "").lower()
    if any(x in lowered for x in [g.lower() for g in GREETINGS]):
        return "مرحبًا! كيف يمكنني مساعدتك اليوم؟"
    if any(x in lowered for x in [q.lower() for q in WHO_ARE_YOU]):
        return BOT_INTRO
    return None


def _groq_api_key() -> str | None:
    return os.getenv(GROQ_API_KEY_ENV_VAR)


def create_chat_llm(
    model: str = APP_GROQ_MODEL_NAME,
    temperature: float = APP_LLM_TEMPERATURE,
    max_tokens: int = APP_LLM_MAX_TOKENS,
):
    return ChatGroq(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=_groq_api_key(),
    )


def create_eval_llms():
    judge_llm = ChatGroq(
        model=EVAL_JUDGE_MODEL_NAME,
        temperature=EVAL_LLM_TEMPERATURE,
        api_key=_groq_api_key(),
    )
    main_llm = ChatGroq(
        model=EVAL_MAIN_MODEL_NAME,
        temperature=EVAL_LLM_TEMPERATURE,
        max_tokens=EVAL_LLM_MAX_TOKENS,
        api_key=_groq_api_key(),
    )
    return judge_llm, main_llm


def build_rag_chain(retriever, llm=None):
    llm = llm or create_chat_llm()

    contextualize_q_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", CONTEXTUALIZE_Q_SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", QA_SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    return create_retrieval_chain(history_aware_retriever, question_answer_chain)
