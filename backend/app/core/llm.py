from openai import AsyncOpenAI
from .config import get_settings

settings = get_settings()

# Initialize OpenAI-compatible client
client = AsyncOpenAI(
    api_key=settings.llm_api_key,
    base_url=settings.llm_api_base,
)


async def chat_completion(
    messages: list[dict],
    temperature: float = 0.7,
    max_tokens: int = 2000,
) -> str:
    """
    Send chat completion request to LLM.

    Args:
        messages: List of message dicts with 'role' and 'content'
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response

    Returns:
        Assistant's response text
    """
    response = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


async def chat_completion_stream(
    messages: list[dict],
    temperature: float = 0.7,
    max_tokens: int = 2000,
):
    """
    Stream chat completion from LLM.

    Yields:
        Chunks of response text
    """
    stream = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
