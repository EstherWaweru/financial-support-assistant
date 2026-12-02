import requests


from app.core.config import get_settings

settings = get_settings()

openrouter_url = settings.openrouter_base_url + "/embeddings"


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError("Input texts cannot contain empty strings.")

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.openrouter_embedding_model,
        "input": texts,
    }

    response = requests.post(
        openrouter_url,
        headers=headers,
        json=payload,
        timeout=60,
    )

    response.raise_for_status()

    result = response.json()

    embedding_items = sorted(
        result["data"],
        key=lambda item: item["index"],
    )

    return [item["embedding"] for item in embedding_items]


def generate_embedding(text: str) -> list[float]:
    embeddings = generate_embeddings([text])
    return embeddings[0]
