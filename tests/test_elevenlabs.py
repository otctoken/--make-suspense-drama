"""No network, API credentials or speech requests needed."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/skills/make-suspense-drama/scripts"))
import elevenlabs_tts as tts


@patch.dict(os.environ, ELEVENLABS_API_KEY="test-only")
@patch.object(tts, "urlopen")
class VoiceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "对白.wav"

    def generate(self, model="eleven_v3"):
        tts.generate("Voice123", "灯塔。", self.out, model)

    def test_missing_key(self, api):
        del os.environ["ELEVENLABS_API_KEY"]
        with self.assertRaisesRegex(RuntimeError, "ELEVENLABS_API_KEY"):
            self.generate()
        api.assert_not_called()
        self.assertFalse(self.out.exists())

    def test_wav_and_no_overwrite(self, api):
        tone = subprocess.check_output([
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=0.3",
            "-f", "mp3", "pipe:1",
        ])
        api.return_value = io.BytesIO(tone)
        self.generate()
        req = api.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.elevenlabs.io/v1/text-to-speech/Voice123?output_format=mp3_44100_128")
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.get_header("Xi-api-key"), "test-only")
        self.assertEqual(json.loads(req.data), {"text": "灯塔。", "model_id": "eleven_v3", "language_code": "zh"})
        with wave.open(str(self.out)) as f:
            self.assertEqual(f.getparams()[:3], (1, 2, 48000))
            self.assertGreater(f.getnframes(), 10000)
        with self.assertRaises(ValueError):
            self.generate()
        api.assert_called_once()

    def test_http_failure(self, api):
        api.side_effect = HTTPError("unused", 401, "test-only", {}, None)
        with self.assertRaisesRegex(RuntimeError, "HTTP 401") as error:
            self.generate()
        self.assertNotIn("test-only", str(error.exception))
        self.assertFalse(self.out.exists())
        api.assert_called_once()

    def test_malformed_audio(self, api):
        api.return_value = io.BytesIO(b"invalid")
        with self.assertRaisesRegex(RuntimeError, "Invalid ElevenLabs audio"):
            self.generate("eleven_multilingual_v2")
        self.assertNotIn("language_code", json.loads(api.call_args.args[0].data))
        self.assertFalse(self.out.exists())
        api.assert_called_once()

    def test_voice_list(self, api):
        api.side_effect = [
            io.BytesIO(b'{"voices": [], "has_more": true, "next_page_token": "p2"}'),
            io.BytesIO(b'{"voices": [{"name": "Test", "voice_id": "ID"}]}'),
        ]
        with redirect_stdout(io.StringIO()) as out:
            tts.list_voices()
        self.assertIn("ID\tTest", out.getvalue())
        self.assertIn("next_page_token=p2", api.call_args.args[0].full_url)
        self.assertEqual(api.call_args.args[0].get_method(), "GET")
