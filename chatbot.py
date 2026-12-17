"""A small, rule-based conversation in the terminal."""


def normalize(message):
    return " ".join(message.lower().split()).rstrip("!?.").strip()


def get_reply(message):
    if message in ("hello", "hi", "hey"):
        return "Hi! How can I help?"
    if message == "how are you":
        return "I'm fine, thanks!"
    if message == "bye":
        return "Goodbye!"
    return "Try saying hello, how are you, or bye."


def main():
    print("Basic Chatbot | Type bye to finish.")
    while True:
        message = normalize(input("You: "))
        print("Bot:", get_reply(message))
        if message == "bye":
            break


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nChat closed.")
