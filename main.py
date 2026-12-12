from LLM.agent import run_agent
from LLM.session_memory import SessionMemory


def main():

    print("=" * 50)
    print("AI-Powered GNS3 Network Agent")
    print("Agentic Network Cloning, Diagnostics and Recovery")
    print("=" * 50)

    print("Type 'exit' to quit.")
    print("Type 'reset' to clear conversation memory.")

    memory = SessionMemory()

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if user_input.lower() == "reset":
            memory.reset()
            print("Conversation memory cleared.")
            continue

        if not user_input:
            continue

        try:
            answer = run_agent(
                user_input,
                memory=memory
            )

            print(f"\nAgent: {answer}")

        except Exception as error:
            # A partially completed tool interaction may be
            # present in memory after an unexpected failure.
            # Reset it until transactional recovery is added.
            memory.reset()
            print(
                "\nAn error interrupted the agent request. "
                "Conversation memory was cleared."
            )
            print(f"Error: {error}")


if __name__ == "__main__":
    main()