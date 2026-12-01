import sys
import time
import threading

from openai import RateLimitError, APIError
from llm_file_assistant import run_assistant


def show_loader(stop_event):
    """Display an animated loading indicator."""
    animation = ["|", "/", "-", "\\"]
    index = 0

    while not stop_event.is_set():
        symbol = animation[index % len(animation)]

        sys.stdout.write(f"\rAssistant is working {symbol}")
        sys.stdout.flush()

        index += 1
        time.sleep(0.15)

    sys.stdout.write("\r" + " " * 40 + "\r")
    sys.stdout.flush()


def run_with_loader(user_query):
    """Run the assistant while displaying a loader."""
    stop_event = threading.Event()

    loader_thread = threading.Thread(
        target=show_loader,
        args=(stop_event,)
    )

    loader_thread.start()

    try:
        response = run_assistant(user_query)
        return response

    finally:
        stop_event.set()
        loader_thread.join()


def main():
    """Run the interactive command-line resume assistant.

    Collects user requests, displays a loading animation while a task runs,
    prints the assistant response, and handles API or unexpected errors.
    """
    print("\n" + "=" * 50)
    print("       WELCOME TO GENAI RESUME ASSISTANT")
    print("=" * 50)

    print("\nI can help you:")
    print("- Read resumes")
    print("- Search for candidate skills")
    print("- List resume files")
    print("- Create summary files")

    print("\nType 'help' to see commands.")
    print("Type 'exit' to close the assistant.")

    while True:
        print("\n" + "-" * 50)

        user_query = input("\nWhat would you like me to do? ").strip()

        if not user_query:
            print("Please enter a command.")
            continue

        if user_query.lower() in ["exit", "quit"]:
            print("\nThank you for using GenAI Resume Assistant!")
            print("Goodbye!")
            break

        if user_query.lower() == "help":
            print("\nAvailable commands:")
            print("1. Read all resumes in the resumes folder.")
            print("2. Find resumes mentioning Python experience.")
            print("3. List all PDF resumes.")
            print("4. Create a summary file for a candidate.")
            print("5. Type exit to close the assistant.")
            continue

        print("\nProcessing your request...")

        try:
            response = run_with_loader(user_query)

            print("\nTask completed successfully!")
            print("\nAssistant:", response)

        except RateLimitError:
            print("\nAPI quota or rate limit issue.")
            print("Note: Rapid Router free models are capped at 60 requests/min and 8 concurrent requests.")

        except APIError as error:
            print("\nRapid Router API error:", error)

        except Exception as error:
            print("\nSomething went wrong:", error)

        print("\nWhat would you like to do next?")
        print("Enter another task, type 'help', or type 'exit'.")


if __name__ == "__main__":
    main()