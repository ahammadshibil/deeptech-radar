"""Offline checks for the paper discovery queue."""
import io
import json
import unittest
from datetime import date
from unittest.mock import patch

import openalex


class DiscoveryTest(unittest.TestCase):
    def test_rank_current_evidence_without_a_reputation_bonus(self):
        work = {
            "title": "Optical receiver measurements",
            "publication_date": date.today().isoformat(),
            "doi": "https://doi.org/example-a",
            "authorships": [{"author": {"display_name": "R Sen"}}],
            "abstract_inverted_index": {"Power": [0]},
        }
        famous = dict(work, title="Other receiver", doi="https://doi.org/example-b",
                      primary_location={"source": {"display_name": "Nature"}},
                      cited_by_count=100)
        results = [work, famous, dict(work, is_retracted=True), dict(work, doi=None)]
        fixture = io.BytesIO(json.dumps({"results": results}).encode())
        with patch.object(openalex.urllib.request, "urlopen", return_value=fixture):
            rows = openalex.recent_works("optical receiver")
        self.assertEqual([r["link"] for r in rows], [work["doi"], famous["doi"]])
        self.assertEqual(rows[0]["_score"], rows[1]["_score"])
        self.assertFalse(rows[0]["institution"])
