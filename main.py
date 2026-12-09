from LLM.agent import run_agent


def main():
    print("=" * 50)
    print("AI-Powered GNS3 Network Agent")
    print("Agentic Network Cloning, Diagnostics and Recovery")
    print("=" * 50)
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if not user_input:
            continue

        try:
            answer = run_agent(user_input)
            print(f"\nAgent: {answer}\n")

        except Exception as error:
            print(
                "\nAgent request failed:",
                type(error).__name__,
                str(error),
            )


if __name__ == "__main__":
    main()
