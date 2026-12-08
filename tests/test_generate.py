import datetime as dt
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

from scripts import generate


class GenerateTests(unittest.TestCase):
    def test_periods_use_utc_date_and_iso_week_year(self):
        date = dt.date(2021, 1, 1)
        self.assertEqual(generate.period_id("daily", date), "daily-2021-01-01")
        self.assertEqual(generate.period_id("weekly", date), "weekly-2020-W53")

    def test_model_request_and_response(self):
        response = {"choices": [{"message": {"content": json.dumps({
            "title": "Open source", "content": "Share an idea."
        })}}]}
        with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(json.dumps(response).encode())) as urlopen:
            draft = generate.generate_draft("daily", "test-token", "collaboration", "example/model")
        self.assertEqual(draft["content"], "Share an idea.")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer " + "test-token")
        self.assertEqual(json.loads(request.data)["model"], "example/model")
        self.assertIn("collaboration", json.loads(request.data)["messages"][1]["content"])

    def test_invalid_model_output_is_rejected(self):
        response = {"choices": [{"message": {"content": '{"title": "", "content": "text"}'}}]}
        with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(json.dumps(response).encode())):
            with self.assertRaises(ValueError):
                generate.generate_draft("daily", "test-token", "topic", "model")

    def test_card_escapes_generated_text_and_respects_reduced_motion(self):
        svg = generate.render_card('<script>& "hello"', "daily")
        root = ET.fromstring(svg)
        self.assertEqual(root.find("{http://www.w3.org/2000/svg}title").text, '<script>& "hello"')
        self.assertNotIn("<script>", svg)
        self.assertIn("prefers-reduced-motion", svg)

    def test_archive_is_written_once_per_period(self):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "posts.json").write_text("[]", encoding="utf-8")
            with mock.patch.object(generate, "SITE", site), \
                 mock.patch.dict("os.environ", {"GITHUB_TOKEN": "test-token"}), \
                 mock.patch("sys.argv", ["generate.py", "daily"]), \
                 mock.patch.object(generate, "generate_draft", return_value={"title": "Hello", "content": "World"}) as model:
                generate.main()
                generate.main()
            posts = json.loads((site / "posts.json").read_text(encoding="utf-8"))
            self.assertEqual(len(posts), 1)
            self.assertEqual(model.call_count, 1)
            self.assertTrue((site / "images" / f'{posts[0]["id"]}.svg').is_file())


if __name__ == "__main__":
    unittest.main()
