# Release Notes Generation Assistant

Python app for release notes generation with retrieval, evaluation metrics, and interactive editing.

![Release Notes Generation Assistant interface](assets/releasenotes-interface.jpg)

## PT-BR

Projeto em Python para geração assistida de release notes a partir de contexto de release e pull requests, com recuperação baseada em TF-IDF, avaliação automática e interface desktop para exploração visual.

### Visão Geral

O projeto simula um pipeline modular de geração de release notes com foco em clareza, rastreabilidade e facilidade de experimentação.

Ele permite:

- carregar contexto de release e PRs em JSON;
- vetorizar títulos e descrições com TF-IDF;
- recuperar os PRs mais relevantes por similaridade;
- gerar uma release note final baseada nos temas recuperados;
- avaliar a saída com `Recall@K` e `Exact Match`;
- testar tudo em uma interface desktop em Python.

### Interface Desktop

A aplicação inclui uma interface visual construída com `tkinter` para facilitar o uso por quem estiver vendo o projeto pela primeira vez.

Na interface é possível:

- editar o contexto da release;
- filtrar PRs por texto;
- revisar, alterar, adicionar e remover PRs;
- definir os `IDs esperados`;
- ajustar a `saída esperada`;
- gerar as notas e ver os PRs recuperados;
- salvar as alterações em `data.json` e `gold.json`.

Fluxo de uso:

1. Escreva no campo de contexto qual é o foco da release.
2. Revise os PRs disponíveis e ajuste os textos se quiser simular outro cenário.
3. Informe quais PRs deveriam ser recuperados.
4. Defina a frase final esperada.
5. Clique em `Gerar Notas` para comparar recuperação, geração e métricas.

### Arquitetura

- `app.py`: interface desktop para testes visuais
- `main.py`: execução via terminal
- `pipeline.py`: orquestração do fluxo principal
- `data_loader.py`: leitura e validação dos arquivos JSON
- `tfidf_encoder.py`: vetorização textual
- `retriever.py`: ranking dos PRs mais relevantes
- `generator.py`: geração da release note
- `evaluator.py`: cálculo das métricas
- `tests/test_pipeline.py`: teste automatizado do pipeline

### Como Executar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

### Como Abrir a Interface

```bash
python3 app.py
```

### Como Testar

```bash
python3 -m unittest discover -s tests -v
```

### Exemplo de Resultado

Com o dataset de exemplo incluído no projeto, a aplicação recupera corretamente os PRs mais relevantes e gera a seguinte saída:

```text
Release notes focadas em correções críticas de acesso e busca.
```

Métricas atuais no exemplo:

- `Recall@K = 1.00`
- `Exact Match = 1.00`

### Estrutura dos Dados

`data.json`

```json
{
  "context": "Correção de bugs críticos de login e melhoria na performance da busca.",
  "prs": [
    {
      "id": 1,
      "title": "Fix login auth timeout",
      "body": "Resolvido erro de timeout ao tentar logar com Google."
    }
  ]
}
```

`gold.json`

```json
{
  "target_ids": [1, 2, 4],
  "expected_output": "Release notes focadas em correções críticas de acesso e busca."
}
```

### Destaques Técnicos

- arquitetura simples e modular;
- interface local para demonstração prática;
- avaliação reproduzível com métricas objetivas;
- suporte a edição interativa de cenários;
- base pronta para evoluir para integração com LLM real.

---

## EN

Python project for assisted release notes generation from release context and pull requests, with TF-IDF-based retrieval, automatic evaluation, and a desktop UI for visual exploration.

### Overview

This project simulates a modular release notes generation pipeline focused on clarity, traceability, and fast experimentation.

It allows you to:

- load release context and pull requests from JSON files;
- vectorize titles and descriptions with TF-IDF;
- retrieve the most relevant pull requests by similarity;
- generate a final release note based on retrieved themes;
- evaluate the output with `Recall@K` and `Exact Match`;
- test the full flow through a Python desktop interface.

### Desktop Interface

The application includes a `tkinter` desktop UI designed to make the project easier to understand and test for first-time users.

Inside the UI you can:

- edit the release context;
- filter pull requests by text;
- review, update, add, and remove pull requests;
- define the expected target IDs;
- adjust the expected final output;
- generate notes and inspect retrieved PRs;
- save changes back to `data.json` and `gold.json`.

Suggested workflow:

1. Describe the main release goal in the context field.
2. Review the available PRs and edit them if you want to simulate a different scenario.
3. Provide the PR IDs that should ideally be retrieved.
4. Define the expected final sentence.
5. Click `Gerar Notas` to compare retrieval, generation, and evaluation metrics.

### Architecture

- `app.py`: desktop UI for visual testing
- `main.py`: terminal entry point
- `pipeline.py`: main orchestration flow
- `data_loader.py`: JSON loading and validation
- `tfidf_encoder.py`: text vectorization
- `retriever.py`: ranking of the most relevant PRs
- `generator.py`: release note generation
- `evaluator.py`: metric calculation
- `tests/test_pipeline.py`: automated pipeline test

### Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

### Open the Desktop App

```bash
python3 app.py
```

### Test

```bash
python3 -m unittest discover -s tests -v
```

### Example Output

With the sample dataset included in the project, the application retrieves the correct PRs and generates:

```text
Release notes focadas em correções críticas de acesso e busca.
```

Current sample metrics:

- `Recall@K = 1.00`
- `Exact Match = 1.00`

### Data Structure

`data.json`

```json
{
  "context": "Correção de bugs críticos de login e melhoria na performance da busca.",
  "prs": [
    {
      "id": 1,
      "title": "Fix login auth timeout",
      "body": "Resolvido erro de timeout ao tentar logar com Google."
    }
  ]
}
```

`gold.json`

```json
{
  "target_ids": [1, 2, 4],
  "expected_output": "Release notes focadas em correções críticas de acesso e busca."
}
```

### Technical Highlights

- simple and modular architecture;
- local desktop interface for hands-on demonstration;
- reproducible evaluation with objective metrics;
- interactive editing for scenario simulation;
- ready to evolve toward a real LLM integration.
