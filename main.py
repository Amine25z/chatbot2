from Model.PrompToVector import text_to_vector
from Model.MetaEmbed import MetaEmbed
from Service.AnswerService import AnswerService


def main():
    while True:
        print("\n===== Agriculture Chatbot =====")
        print("1 - Add Question and Answer")
        print("2 - Interact with Chatbot")
        print("0 - Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            question = input("\nEnter the question: ").strip()
            answer = input("Enter the answer: ").strip()

            if not question or not answer:
                print("Error: Question and answer cannot be empty.")
                continue

            success = AnswerService.register_question_answer(
                question,
                answer
            )

            if success:
                print("Question and answer registered successfully!")
            else:
                print("Failed to register question and answer.")

        elif choice == "2":
            question = input("\nAsk the agriculture chatbot: ").strip()

            if not question:
                print("Please enter a question.")
                continue

            answer = AnswerService.get_answer(question)

            if answer is not None:
                print(f"\nChatbot: {answer}")
            else:
                print("\nChatbot: Sorry, I couldn't find a sufficiently relevant answer.")

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid option. Please choose 1, 2, or 0.")


if __name__ == "__main__":
    main()
