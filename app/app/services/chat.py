import json

import requests

from app.core.config import get_settings
from app.utils.llm_tools import TRANSACTION_TOOLS

from app.utils.llm_tool_executor import execute_tool_call

MAX_TOOL_ROUNDS = 3  # This is for defining the max number of times the model can call the tools before producing final result

settings = get_settings()

openrouter_url = settings.openrouter_base_url + "/chat/completions"


def llm_chat(
    messages: list[dict], external_customer_id: str | None, context: str | None
) -> dict:
    """
    :param messages:
    :param external_customer_id: This is for development only. In production use the financial provider customer id
    :param context: This is the rag context by using semantic search on data stored in db
    :return:
    """

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
    }
    conversation_messages = [
        {
            "role": "system",
            "content": (
                "You are a professional financial "
                "customer support assistant. "
                "Use available tools when transaction-specific "
                "information is required. "
                "Only report transaction details returned by tools. "
                "Answer the customer's latest question directly. "
                "Use previous messages as context, but do not repeat "
                "previous responses unless asked. "
                "Never infer completion times from transaction status."
                "Provide clear and concise responses. "
                "Never invent transaction information."
                "Use the provided knowledge context to answer general "
                "banking and product policy questions. "
                "Only use information explicitly supported by the context. "
                "If the context does not contain enough information, "
                "explain that you don't have sufficient information. "
                "Never treat retrieved knowledge as transaction-specific data. "
                "Keep responses concise, ideally within 100 words. "
                "Do not omit important conditions, exceptions, or qualifications "
                "from the provided knowledge context just to keep responses short."
                "Preserve important conditions, exceptions, and qualifications "
                "from retrieved knowledge when they are relevant to the customer's question. "
                "Do not omit these details when summarizing policy information."
                "\n\n"
                "KNOWLEDGE CONTEXT:\n"
                f"{context if context else 'No knowledge context provided.'}"
            ),
        },
        *messages,
    ]
    tool_messages = []

    for round_number in range(MAX_TOOL_ROUNDS + 1):

        payload = {
            "model": settings.openrouter_model,
            "messages": conversation_messages,
            "temperature": 0.3,
            "tools": TRANSACTION_TOOLS,
            "tool_choice": "auto",
        }

        response = requests.post(
            url=openrouter_url,
            headers=headers,
            json=payload,
            timeout=30.0,
        )
        if not response.ok:
            print("OpenRouter status:", response.status_code)
            print("OpenRouter error:", response.text)
            print("Retry after:", response.headers.get("Retry-After"))

        response.raise_for_status()

        result = response.json()

        assistant_message = result["choices"][0]["message"]

        tool_calls = assistant_message.get("tool_calls")

        # No tool requested: return the normal response.
        if not tool_calls:

            return {
                "response": assistant_message.get("content") or "",
                "tool_messages": tool_messages,
            }

        # Prevent additional tool execution after the limit.
        if round_number == MAX_TOOL_ROUNDS:
            return {
                "response": "I couldn't complete your request. Please try again or contact support.",
                "tool_messages": tool_messages,
            }

        # Add the assistant's original tool request to the conversation.

        assistant_tool_message = {
            "role": "assistant",
            "content": assistant_message.get("content"),
            "tool_calls": tool_calls,
        }

        conversation_messages.append(assistant_message)
        tool_messages.append(assistant_tool_message)

        # Execute each requested tool.
        for tool_call in tool_calls:
            tool_result = execute_tool_call(
                tool_call=tool_call,
                external_customer_id=external_customer_id,
            )
            tool_response = {
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": json.dumps(tool_result),
            }

            conversation_messages.append(tool_response)
            tool_messages.append(tool_response)

    return {
        "response": "Unable to complete your request",
        "tool_messages": tool_messages,
    }
