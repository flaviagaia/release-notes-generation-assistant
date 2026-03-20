from sklearn.feature_extraction.text import TfidfVectorizer


class tfidfEncoder:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))

    def fit_transform(self, texts):
        """Ajusta o vocabulário e transforma os PRs em vetores densos."""
        return self.vectorizer.fit_transform(texts).toarray()

    def transform(self, text):
        """Converte o contexto da release em vetor usando o fit prévio."""
        return self.vectorizer.transform([text]).toarray()
