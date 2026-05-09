import json
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import pika
from dotenv import load_dotenv
from groq import Groq


def _get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


def _parse_amqp_url() -> str:
    return (
        _get_env("AI_BOT_RMQ_URL")
        or _get_env("RABBITMQ_URL")
        or "amqp://guest:guest@localhost:5672/"
    )


def _parse_queue() -> str:
    return _get_env("AI_BOT_RMQ_QUEUE") or _get_env("RABBITMQ_QUEUE") or "bot.rpc"


def _groq_client() -> Groq:
    api_key = _get_env("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GROQ_API_KEY")
    return Groq(api_key=api_key)


def _history_to_messages(history: Any) -> List[Dict[str, str]]:
    if not isinstance(history, list):
        return []
    messages: List[Dict[str, str]] = []
    for item in history:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant", "system") and isinstance(content, str) and content.strip():
            messages.append({"role": role, "content": content})
    return messages


def answer_chat(question: str, chat_history: Any) -> Dict[str, Any]:
    client = _groq_client()
    configured_model = _get_env("GROQ_MODEL")
    candidate_models = (
        [configured_model] if configured_model else []
    ) + [
        "llama-3.3-70b-versatile",
        "llama-3.3-8b-instant",
    ]
    temperature = float(_get_env("GROQ_TEMPERATURE", "0.2") or 0.2)
    max_tokens = int(_get_env("GROQ_MAX_TOKENS", "700") or 700)

    system_prompt = _get_env(
        "BOT_SYSTEM_PROMPT",
        "أنت مساعد طبي عربي. قدّم معلومات عامة فقط ولا تعتبر بديلاً عن الطبيب. "
        "قدّم إجابة واضحة ومختصرة، واذكر متى يجب مراجعة الطبيب أو الطوارئ.",
    )

    messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
    messages.extend(_history_to_messages(chat_history))
    messages.append({"role": "user", "content": question})

    last_error: Optional[Exception] = None
    for model in candidate_models:
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = ""
            if completion and completion.choices:
                choice = completion.choices[0]
                if (
                    choice
                    and getattr(choice, "message", None)
                    and getattr(choice.message, "content", None)
                ):
                    content = choice.message.content

            return {
                "answer": content.strip(),
                "citations": [],
                "provider": "groq",
                "model": model,
            }
        except Exception as e:
            last_error = e
            msg = str(e)
            if "model_decommissioned" in msg or "decommissioned" in msg or "model" in msg and "no longer supported" in msg:
                continue
            if "not_found" in msg or "does not exist" in msg:
                continue
            raise

    raise last_error if last_error else RuntimeError("Groq request failed")


def handle_request(packet: Dict[str, Any]) -> Tuple[Dict[str, Any], bool]:
    pattern = packet.get("pattern")
    data = packet.get("data") or {}

    if pattern == "bot.chat":
        question = ""
        history: Any = []
        if isinstance(data, dict):
            question = str(data.get("question") or "")
            history = data.get("chat_history") or []
        if not question.strip():
            return {"error": "Missing question"}, True
        try:
            return answer_chat(question, history), True
        except Exception as e:
            message = str(e)
            if "Error code: 403" in message or "Access denied" in message:
                return {
                    "available": False,
                    "error": "تم رفض الوصول إلى Groq (403). غالباً السبب حظر حسب المنطقة/الشبكة. جرّب VPN أو شبكة أخرى.",
                }, True
            return {"error": message, "available": False}, True

    if pattern == "bot.rebuild_index":
        return {"ok": True, "available": True}, True

    return {"error": "Unknown pattern", "pattern": pattern}, True


def main() -> int:
    load_dotenv()

    amqp_url = _parse_amqp_url()
    queue = _parse_queue()
    prefetch = int(_get_env("WORKER_PREFETCH", "1") or 1)

    params = pika.URLParameters(amqp_url)
    params.heartbeat = int(_get_env("AMQP_HEARTBEAT", "30") or 30)
    params.blocked_connection_timeout = int(
        _get_env("AMQP_BLOCKED_CONNECTION_TIMEOUT", "30") or 30
    )

    while True:
        try:
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue=queue, durable=True)
            channel.basic_qos(prefetch_count=prefetch)

            def on_message(ch, method, properties, body):
                try:
                    packet = json.loads(body.decode("utf-8"))
                except Exception:
                    packet = {}

                response, _ = handle_request(packet if isinstance(packet, dict) else {})

                reply_to = getattr(properties, "reply_to", None)
                correlation_id = getattr(properties, "correlation_id", None)

                if reply_to and correlation_id:
                    ch.basic_publish(
                        exchange="",
                        routing_key=reply_to,
                        body=json.dumps(response, ensure_ascii=False).encode("utf-8"),
                        properties=pika.BasicProperties(
                            correlation_id=correlation_id,
                            content_type="application/json",
                        ),
                    )

                ch.basic_ack(delivery_tag=method.delivery_tag)

            channel.basic_consume(queue=queue, on_message_callback=on_message, auto_ack=False)
            channel.start_consuming()
        except KeyboardInterrupt:
            return 0
        except Exception:
            time.sleep(2)
            continue


if __name__ == "__main__":
    raise SystemExit(main())
