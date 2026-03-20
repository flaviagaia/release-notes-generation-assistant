import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from pipeline import releaseNotesPipeline  # noqa: E402


class ReleaseNotesPipelineTest(unittest.TestCase):
    def test_pipeline_matches_expected_output_and_retrieval(self):
        pipeline = releaseNotesPipeline(
            str(PROJECT_ROOT / "data.json"),
            str(PROJECT_ROOT / "gold.json"),
        )

        notes, metrics, relevant_prs = pipeline.run()

        self.assertEqual(
            notes,
            "Release notes focadas em correções críticas de acesso e busca.",
        )
        self.assertEqual(metrics["exact_match"], 1.0)
        self.assertEqual(metrics["recall"], 1.0)
        self.assertEqual([pr["id"] for pr in relevant_prs], [1, 2, 4])


if __name__ == "__main__":
    unittest.main()
