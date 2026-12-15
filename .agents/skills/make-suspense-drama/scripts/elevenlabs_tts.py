"""ElevenLabs Chinese speech for one line at a time. Python stdlib + FFmpeg."""
import argparse
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import wave


def request(path, body=None):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise RuntimeError("Set ELEVENLABS_API_KEY in the task runtime environment.")
    if not key.isascii() or not key.isprintable():
        raise RuntimeError("Check the ELEVENLABS_API_KEY format.")
    req = Request("https://api.elevenlabs.io" + path)
    req.add_unredirected_header("xi-api-key", key)
    if body is not None:
        req.data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "audio/mpeg")
    try:
        with urlopen(req, timeout=120) as response:
            return response.read()
    except HTTPError as exc:
        hint = {
            401: "Check API key, permissions and credits.",
            403: "Check API key permissions and plan.",
            404: "Check voice ID and access.",
            422: "Check voice, model and text.",
            429: "Check quota and rate limits.",
        }.get(exc.code, "Check service availability.")
        raise RuntimeError(f"ElevenLabs HTTP {exc.code}. {hint}") from None
    except (OSError, HTTPException):
        raise RuntimeError("ElevenLabs connection failed. Check usage before retrying.") from None


def list_voices():
    params = {"page_size": 100}
    while True:
        page = json.loads(request("/v2/voices?" + urlencode(params)))
        for v in page["voices"]:
            print(v["voice_id"], v["name"], v.get("category", ""), sep="\t")
        if not page.get("has_more"):
            break
        params["next_page_token"] = page["next_page_token"]


def generate(voice_id, text, output, model):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", voice_id) or not text.strip():
        raise ValueError("Provide a voice ID and nonempty line.")
    if output.suffix.lower() != ".wav" or output.exists() or output.is_symlink():
        raise ValueError("Choose a new .wav path.")
    if not shutil.which("ffmpeg"):
        raise RuntimeError("Install FFmpeg before generating speech.")
    output.parent.mkdir(parents=True, exist_ok=True)
    body = {"text": text.strip(), "model_id": model}
    if model == "eleven_v3":
        body["language_code"] = "zh"
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        audio = request(f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128", body)
        wav = Path(tmp) / "line.wav"
        result = subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-f", "mp3", "-i", "pipe:0",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav),
        ], input=audio, stderr=subprocess.PIPE)
        if result.returncode:
            raise RuntimeError("Invalid ElevenLabs audio. Check usage before retrying.")
        with wave.open(str(wav), "rb") as f:
            duration = f.getnframes() / f.getframerate()
            if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (48000, 1, 2) or duration < .1:
                raise RuntimeError("Unexpected WAV format or duration.")
        os.link(wav, output)  # Publish only a complete file, without replacing an existing take.
    print(f"ElevenLabs · {model} · {duration:.3f}s · 48000 Hz · {output}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list-voices", action="store_true", help="List account voices without synthesis")
    mode.add_argument("--voice-id", help="Selected ElevenLabs voice ID")
    cli.add_argument("--text", help="One Chinese line. Use - to read from stdin")
    cli.add_argument("--model-id", choices=["eleven_v3", "eleven_multilingual_v2"], default="eleven_v3")
    cli.add_argument("--output", type=Path, help="New WAV file")
    args = cli.parse_args()
    if args.list_voices:
        if args.text or args.output:
            cli.error("--list-voices does not take --text or --output")
        list_voices()
    else:
        if not args.text or not args.output:
            cli.error("--voice-id requires --text and --output")
        text = sys.stdin.read() if args.text == "-" else args.text
        generate(args.voice_id, text, args.output, args.model_id)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, wave.Error) as error:
        sys.exit(f"ElevenLabs failed: {error}")
