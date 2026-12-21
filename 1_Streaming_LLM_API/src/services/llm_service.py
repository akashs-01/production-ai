import asyncio

async def fake_llm_call(
        message: str,
        temperature: float = 0.7
) -> str:
    """
    Simulate a normal LLM API call.
    """

    await asyncio.sleep(2)

    return (
        f"Here is a answer for: '{message}'."
    )

async def call_llm_with_retry(
        message: str,
        temperature: float = 0.7,
        max_attempts: int = 3
) -> str:
    """
    Demonstrate where rery logic belongs.
    """

    for attempt in range(1, max_attempts+1):
        try:
            return await fake_llm_call(
                message=message,
                temperature=temperature
            )
        except Exception:
            if attempt == max_attempts:
                raise

            await asyncio.sleep(1)

async def stream_llm_words(message: str):
    """
    Simulate streaming tokens/words from LLM
    """

    answer = (
        f"You asked: {message}."
        "This answer is being streamed word by word."
    )

    for word in answer.split():
        await asyncio.sleep(0.12)

        # SSE
        yield f"data: {word} \n\n"

    yield "event: done\ndata: completed\n\n"