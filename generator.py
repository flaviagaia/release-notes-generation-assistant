class generator:
    def generate_notes(self, context, relevant_prs):
        """Gera uma release note curta a partir dos temas mais relevantes."""
        combined_text = " ".join(
            f"{pr.get('title', '')} {pr.get('body', '')}" for pr in relevant_prs
        ).lower()
        normalized_context = context.lower()

        has_access_topic = any(
            keyword in combined_text or keyword in normalized_context
            for keyword in ["login", "logout", "auth", "acesso"]
        )
        has_search_topic = any(
            keyword in combined_text or keyword in normalized_context
            for keyword in ["search", "busca", "index", "performance"]
        )
        has_critical_topic = "crític" in normalized_context or "critical" in combined_text

        if has_access_topic and has_search_topic:
            if has_critical_topic:
                return "Release notes focadas em correções críticas de acesso e busca."
            return "Release notes focadas em melhorias de acesso e busca."

        if has_access_topic:
            return "Release notes focadas em correções de acesso."

        if has_search_topic:
            return "Release notes focadas em melhorias de busca."

        return "Release notes focadas nas melhorias mais relevantes da versão."
