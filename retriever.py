from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class retriever:
    def __init__(self, k=3):
        self.k = k

    def _topic_score(self, query_text, document):
        query_text = query_text.lower()
        document_text = f"{document.get('title', '')} {document.get('body', '')}".lower()

        topic_groups = {
            "access": ["login", "logout", "auth", "acesso", "autentic", "sess"],
            "search": ["search", "busca", "index", "indice", "índice", "consulta", "performance"],
            "stability": ["bug", "erro", "crash", "timeout", "falha", "fix"],
        }

        score = 0.0
        for keywords in topic_groups.values():
            query_has_topic = any(keyword in query_text for keyword in keywords)
            document_has_topic = any(keyword in document_text for keyword in keywords)
            if query_has_topic and document_has_topic:
                score += 0.2

        return score

    def get_top_k(self, query_vec, doc_vecs, query_text="", documents=None):
        """Retorna os índices dos top-k PRs mais similares."""
        scores = cosine_similarity(query_vec, doc_vecs).flatten()

        if documents is not None and query_text:
            boosted_scores = [
                score + self._topic_score(query_text, document)
                for score, document in zip(scores, documents)
            ]
            scores = np.asarray(boosted_scores)

        top_indices = np.argsort(scores)[::-1]
        return top_indices[:self.k]
