from data_loader import dataLoader
from tfidf_encoder import tfidfEncoder
from retriever import retriever
from generator import generator
from evaluator import evaluator


class releaseNotesPipeline:
    def __init__(self, data_path, gold_path):
        self.loader = dataLoader()
        self.encoder = tfidfEncoder()
        self.retriever = retriever(k=3)
        self.generator = generator()
        self.evaluator = evaluator()
        self.data_path = data_path
        self.gold_path = gold_path

    def run(self):
        data = self.loader.load_data(self.data_path)
        gold = self.loader.load_data(self.gold_path)
        return self.run_from_payload(data, gold)

    def run_from_payload(self, data, gold):
        self._validate_payload(data, gold)

        pr_texts = [f"{pr.get('title', '')} {pr.get('body', '')}" for pr in data["prs"]]
        pr_vectors = self.encoder.fit_transform(pr_texts)
        query_vec = self.encoder.transform(data["context"])

        top_indices = self.retriever.get_top_k(
            query_vec,
            pr_vectors,
            query_text=data["context"],
            documents=data["prs"],
        )
        relevant_prs = [data["prs"][i] for i in top_indices]
        retrieved_ids = [pr["id"] for pr in relevant_prs]

        notes = self.generator.generate_notes(data["context"], relevant_prs)

        metrics = self.evaluator.calculate_metrics(
            retrieved_ids,
            gold["target_ids"],
            notes,
            gold.get('expected_output', "")
        )

        return notes, metrics, relevant_prs

    def _validate_payload(self, data, gold):
        if "context" not in data or "prs" not in data:
            raise ValueError("Os dados de entrada devem conter 'context' e 'prs'.")

        if not isinstance(data["prs"], list) or not data["prs"]:
            raise ValueError("'prs' deve ser uma lista não vazia.")

        if "target_ids" not in gold:
            raise ValueError("Os dados gold devem conter 'target_ids'.")
