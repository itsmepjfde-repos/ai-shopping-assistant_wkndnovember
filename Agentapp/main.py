import asyncio

from app_config import get_settings
from logging_config import configure_logging
from agents import ShoppingAssistant


async def main() -> None:
    configure_logging()
    settings = get_settings()
    assistant = ShoppingAssistant(settings)
    print("Agentic Shopping Assistant")
    print("Type 'exit' to quit.\n")

    while True:
        query = input("You: ").strip()
        if query.lower() in {"exit", "quit"}:
            break
        if not query:
            continue
        try:
            result = await assistant.run(query)
            print("\nResult:")
            for name, value in result.items():
                print(f"{name}: {value}")
            print()
        except Exception as exc:
            print(f"Error: {exc}\n")


if __name__ == "__main__":
    asyncio.run(main())
