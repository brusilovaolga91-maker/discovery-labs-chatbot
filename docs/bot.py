import json
import re
from pathlib import Path

from nltk.stem.snowball import SnowballStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# приводим слова к основе, чтобы "работаете", "работа", "работать" совпадали
stemmer = SnowballStemmer("russian")

word_re = re.compile(r"[а-яёa-z0-9]+")

# служебные слова отбрасываем, иначе они дают ложные совпадения
# (например "какая" даёт основу "как" и цепляется к "как пользоваться")
stopwords = {
    "и", "в", "во", "что", "он", "на", "я", "с", "со", "как", "а", "то",
    "все", "так", "его", "но", "да", "ты", "к", "у", "же", "вы", "за", "бы",
    "по", "её", "ее", "мне", "вот", "от", "меня", "о", "из", "ему", "ну",
    "ли", "или", "это", "эта", "этот", "мы", "нас", "ваш", "ваша", "ваши",
    "вам", "вас", "бот", "можно", "будет", "есть", "пожалуйста",
    "подскажите", "подскажи", "скажите",
}
stop_stems = {stemmer.stem(w) for w in stopwords}


def tokens(text):
    return [s for s in (stemmer.stem(w) for w in word_re.findall(text.lower()))
            if s not in stop_stems]


def stems(text):
    return set(tokens(text))


class ChatBot:
    def __init__(self, knowledge_path="knowledge.json", mode="tfidf"):
        # mode="keywords" - совпадение по ключевым словам
        # mode="tfidf" - близость фразы к примерам по TF-IDF
        self.mode = mode
        self.threshold = 0.2  # минимальная похожесть для tfidf, ниже - не поняли

        data = json.loads(Path(knowledge_path).read_text(encoding="utf-8"))

        self.intents = [] # для режима keywords: (наборы основ, ответ)
        docs = [] # для режима tfidf: примеры фраз
        
        self.doc_response = []
        for item in data:
            patterns = [stems(kw) for kw in item["keywords"]]
            self.intents.append((patterns, item["response"]))

            phrases = item["keywords"] + item.get("examples", [])
            for phrase in phrases:
                docs.append(phrase)
                self.doc_response.append(item["response"])

        # общий с матчером токенайзер: разбиваем фразу на основы слов
        self.vectorizer = TfidfVectorizer(analyzer=tokens)
        self.matrix = self.vectorizer.fit_transform(docs)

        self.fallback = (
            "Я вас не совсем понял. Можно переформулировать? "
            "Я отвечаю про поступление, факультеты, формы обучения, стоимость, "
            "бюджетные места, график работы, контакты и адрес."
        )

    def reply(self, message):
        if self.mode == "keywords":
            return self._reply_keywords(message)
        return self._reply_tfidf(message)

    def _reply_keywords(self, message):
        tokens_set = stems(message)
        if not tokens_set:
            return self.fallback

        best_response = None
        best_score = 0
        for patterns, response in self.intents:
            # фраза считается совпавшей, если все её слова есть во вводе
            score = sum(1 for p in patterns if p and p <= tokens_set)
            if score > best_score:
                best_score = score
                best_response = response

        return best_response if best_response else self.fallback

    def _reply_tfidf(self, message):
        vector = self.vectorizer.transform([message])
        sims = cosine_similarity(vector, self.matrix)[0]
        best = sims.argmax()
        if sims[best] < self.threshold:
            return self.fallback
        return self.doc_response[best]
