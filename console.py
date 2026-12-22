import sys

from bot import ChatBot


def main():
    # на Windows консоль по умолчанию не в utf-8, иначе кириллица бьётся
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")

    bot = ChatBot(mode="tfidf")
    print("Бот приёмной комиссии ООО «Дискавери Лабс». Учебная демонстрация. Напишите вопрос или 'выход' для завершения.\n")

    while True:
        try:
            message = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if message.lower() in ("выход", "exit", "quit"):
            print("Бот: Всего доброго!")
            break
        if not message:
            continue

        print("Бот:", bot.reply(message))


if __name__ == "__main__":
    main()
