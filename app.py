import os
import subprocess
import sys

# Force UTF-8 encoding for stdout/stderr to avoid UnicodeEncodeError on Windows
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

import streamlit as st

from src.app_state import to_langchain_chat_history
from src.chains import build_rag_chain, get_smalltalk_reply
from src.config import DATA_FOLDER
from src.retrievers import get_retriever
from src.safety import EMERGENCY_RESPONSE, MEDICAL_DISCLAIMER, detect_emergency_symptoms
from src.utils import format_citations, get_logger, setup_logging


setup_logging()
logger = get_logger(__name__)


st.markdown(
    """
    <style>
    html, body, .main { direction: rtl; text-align: right; }
    .st-chat-message > div { direction: rtl; text-align: right; }
    .stTextInput>div>input { direction: rtl; text-align: right; }
    .stSidebar > div { direction: rtl; text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def cached_retriever():
    return get_retriever()


@st.cache_resource
def cached_rag_chain():
    return build_rag_chain(cached_retriever())


def save_uploaded_file(uploaded_file) -> str:
    os.makedirs(DATA_FOLDER, exist_ok=True)
    file_path = os.path.join(DATA_FOLDER, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path


def append_disclaimer(answer: str) -> str:
    if not answer:
        return MEDICAL_DISCLAIMER
    if MEDICAL_DISCLAIMER in answer:
        return answer
    return f"{answer}\n\n{MEDICAL_DISCLAIMER}"


def render_citations(context_docs) -> None:
    citations = format_citations(context_docs)
    if not citations:
        return
    st.markdown("**المصادر**")
    for item in citations:
        st.markdown(f"- {item}")


def rebuild_index() -> None:
    script_path = os.path.join("scripts", "build_index.py")
    subprocess.run([sys.executable, script_path], check=True)
    st.cache_resource.clear()


def main():
    st.title("المساعد الطبي الذكي")

    with st.sidebar:
        st.header("إدارة المعرفة")
        uploaded_files = st.file_uploader(
            "ارفع ملفات PDF/JSON طبية",
            type=["pdf", "json"],
            accept_multiple_files=True,
        )
        if uploaded_files and st.button("تحديث قاعدة البيانات"):
            with st.spinner("جارٍ معالجة الملفات وبناء الفهرس..."):
                for uploaded_file in uploaded_files:
                    save_uploaded_file(uploaded_file)
                try:
                    rebuild_index()
                    st.success("تم تحديث قاعدة البيانات بنجاح.")
                except Exception as exc:
                    logger.exception("Index rebuild failed")
                    st.error(f"حدث خطأ أثناء التحديث: {exc}")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("citations"):
            render_citations(msg["citations"])

    user_prompt = st.chat_input("اكتب سؤالك هنا...")
    if not user_prompt:
        return

    st.chat_message("user").markdown(user_prompt)
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    if detect_emergency_symptoms(user_prompt):
        st.chat_message("assistant").markdown(EMERGENCY_RESPONSE)
        st.session_state.messages.append({"role": "assistant", "content": EMERGENCY_RESPONSE})
        return

    smalltalk = get_smalltalk_reply(user_prompt)
    if smalltalk:
        st.chat_message("assistant").markdown(smalltalk)
        st.session_state.messages.append({"role": "assistant", "content": smalltalk})
        return

    try:
        chain = cached_rag_chain()
        chat_history = to_langchain_chat_history(st.session_state.messages[:-1])
        result = chain.invoke({"input": user_prompt, "chat_history": chat_history})
        answer = append_disclaimer(result.get("answer", ""))
        context_docs = result.get("context", [])

        st.chat_message("assistant").markdown(answer)
        render_citations(context_docs)
        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "citations": context_docs}
        )
    except Exception as exc:
        logger.exception("Chat request failed")
        error_msg = str(exc)
        if "403" in error_msg:
            st.error(
                "❌ **تم رفض الوصول (403 Forbidden)**\n\n"
                "الأسباب المحتملة:\n"
                "1. **الحظر الجغرافي**: أنت في دولة محظورة من Groq. **الحل:** شغل VPN على دولة مسموحة (مثل أمريكا/أوروبا).\n"
                "2. **مفتاح API غير صالح**: انتهت صلاحيته أو غير صحيح. **الحل:** أنشئ مفتاحاً جديداً من [Groq Console](https://console.groq.com/keys)."
            )
        else:
            st.error(f"حدث خطأ غير متوقع: {error_msg}")


if __name__ == "__main__":
    main()
