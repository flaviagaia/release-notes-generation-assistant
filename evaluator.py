class evaluator:
    def calculate_metrics(self, retrieved_ids, gold_ids, generated_text, expected_text):
        """Avalia a precisão do pipeline."""
        # Recall@K
        ret_set = set(str(i) for i in retrieved_ids)
        gold_set = set(str(i) for i in gold_ids)
        
        recall = len(ret_set & gold_set) / len(gold_set) if gold_set else 0.0
        
        # Exact Match (Geralmente para a string final)
        exact_match = 1.0 if generated_text.strip() == expected_text.strip() else 0.0
        
        return {"recall": recall, "exact_match": exact_match}