from pipeline import releaseNotesPipeline


def testar_desafio():
    print("🚀 Iniciando Teste do Pipeline de Release Notes...")

    DATA_PATH = "data.json"
    GOLD_PATH = "gold.json"

    try:
        pipeline = releaseNotesPipeline(DATA_PATH, GOLD_PATH)
        notes, metrics, relevant_prs = pipeline.run()

        print("\n✅ Execução concluída com sucesso!")
        print("-" * 40)
        print("🔎 PRS RECUPERADOS:")
        for pr in relevant_prs:
            print(f"   - #{pr['id']}: {pr['title']}")
        print("-" * 40)
        print("📝 NOTAS GERADAS:")
        print(notes)
        print("-" * 40)
        print("📊 MÉTRICAS:")
        print(f"   Recall@K: {metrics['recall']:.2f}")
        print(f"   Exact Match: {metrics['exact_match']}")
        print("-" * 40)

    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")


if __name__ == "__main__":
    testar_desafio()
