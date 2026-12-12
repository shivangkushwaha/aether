import asyncio

from app.services.llm_service import get_llm


async def main():
    llm = get_llm()

    response = await llm.ainvoke(
        "Reply with exactly: AETHER LLM connection successful"
    )

    print(response.content)


if __name__ == "__main__":
    asyncio.run(main())