from langchain_core.messages import AIMessage, HumanMessage


def to_langchain_chat_history(messages: list[dict]) -> list:
    history = []
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content", "")
        if role == "user":
            history.append(HumanMessage(content=content))
        elif role == "assistant":
            history.append(AIMessage(content=content))
    return history

