import json
import os


class dataLoader:
    def load_data(self, file_path):
        """Carrega e valida dados de arquivos JSON."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except json.JSONDecodeError:
            raise ValueError(f"O arquivo {file_path} não é um JSON válido.")

        if not isinstance(payload, dict):
            raise ValueError("O conteúdo do JSON deve ser um objeto.")

        return payload
