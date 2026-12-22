import unittest

from bot import ChatBot


class KeywordModeTest(unittest.TestCase):
    def setUp(self):
        self.bot = ChatBot(mode="keywords")

    def test_greeting(self):
        self.assertIn("Чем могу помочь", self.bot.reply("Привет"))

    def test_word_forms(self):
        # разные формы слова должны распознаваться за счёт стемминга
        self.assertIn("9:00 до 20:00", self.bot.reply("Когда вы работаете?"))
        self.assertIn("9:00 до 20:00", self.bot.reply("Какой у вас график работы"))

    def test_admission(self):
        self.assertIn("ЕГЭ", self.bot.reply("как поступить"))

    def test_contacts(self):
        self.assertIn("info@disclabs.ru", self.bot.reply("как с вами связаться"))

    def test_unknown(self):
        self.assertIn("не совсем понял", self.bot.reply("какая завтра погода в париже"))


class TfidfModeTest(unittest.TestCase):
    def setUp(self):
        self.bot = ChatBot(mode="tfidf")

    def test_greeting(self):
        self.assertIn("Чем могу помочь", self.bot.reply("здравствуйте"))

    def test_paraphrase(self):
        # формулировка не из ключевых слов, но близкая по смыслу к примерам
        self.assertIn("9:00 до 20:00", self.bot.reply("подскажите режим работы приёмной"))
        self.assertIn("info@disclabs.ru", self.bot.reply("по какому номеру вам можно позвонить"))

    def test_tuition(self):
        self.assertIn("80 000", self.bot.reply("а сколько стоит год обучения"))

    def test_forms(self):
        self.assertIn("онлайн", self.bot.reply("можно ли учиться дистанционно"))

    def test_unknown(self):
        self.assertIn("не совсем понял", self.bot.reply("какая завтра погода в париже"))

    def test_empty(self):
        self.assertIn("не совсем понял", self.bot.reply("?!..."))


if __name__ == "__main__":
    unittest.main()
