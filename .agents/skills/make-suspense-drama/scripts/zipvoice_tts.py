"""Mandarin ZipVoice inference. Run from the repository root via npm run voice."""
import argparse
from pathlib import Path
import subprocess
import sys

import numpy as np
import sherpa_onnx as sherpa

CACHE = Path(".cache/zipvoice")
MODEL = CACHE / "sherpa-onnx-zipvoice-zh-en-emilia"
LEXICON = CACHE / "sherpa-onnx-zipvoice-distill-int8-zh-en-emilia/lexicon.txt"


def load_tts(threads):
    # The full (not distilled) FP32 encoder/decoder share the newer lexicon's token set.
    voice = sherpa.OfflineTtsZipvoiceModelConfig(
        tokens=str(MODEL / "tokens.txt"),
        encoder=str(MODEL / "text_encoder.onnx"),
        decoder=str(MODEL / "fm_decoder.onnx"),
        vocoder=str(MODEL / "vocos_24khz.onnx"),
        lexicon=str(LEXICON),
        guidance_scale=1.0,
    )
    cfg = sherpa.OfflineTtsConfig(model=sherpa.OfflineTtsModelConfig(
        zipvoice=voice, num_threads=threads, provider="cpu"))
    if not cfg.validate():
        raise ValueError("ZipVoice model missing or invalid. Run bash tools/setup.sh")
    return sherpa.OfflineTts(cfg)


def generate(args):
    if not args.prompt_wav.is_file():
        raise ValueError("Missing reference recording")
    if args.output.exists() or args.output.suffix.lower() != ".wav":
        raise ValueError("Choose a new .wav output path")
    if not args.text.strip() or not args.prompt_text.strip():
        raise ValueError("Both transcripts must be nonempty")
    if not (0 < args.speed <= 2 and args.steps > 0 and args.threads > 0):
        raise ValueError("Invalid speed, steps or thread count")
    pcm = subprocess.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-i", str(args.prompt_wav.resolve()),
        "-ac", "1", "-ar", "24000", "-f", "f32le", "-"])
    ref = np.frombuffer(pcm, dtype="<f4")
    if not ref.size or not np.isfinite(ref).all() or ref.std() < 1e-5:
        raise ValueError("Empty or silent reference recording")
    cfg = sherpa.GenerationConfig()
    cfg.reference_audio = ref
    cfg.reference_sample_rate = 24000
    cfg.reference_text = args.prompt_text
    cfg.speed = args.speed
    cfg.num_steps = args.steps
    tts = load_tts(args.threads)
    audio = tts.generate(args.text, cfg)
    samples = np.asarray(audio.samples, dtype="<f4")
    rate = audio.sample_rate
    if rate != 24000 or samples.size < rate // 10 or not np.isfinite(samples).all() or samples.std() < 1e-5:
        raise ValueError("ZipVoice produced invalid audio")
    samples = samples / max(1.0, abs(samples).max() / 0.93)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "f32le", "-ac", "1",
                    "-ar", str(rate), "-i", "-", "-ar", "48000", "-c:a", "pcm_s16le",
                    str(args.output.resolve())], input=samples.tobytes(), check=True)
    print(f"ZipVoice FP32 · {samples.size / rate:.3f}s · 48000 Hz · {args.output}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prompt-wav", required=True, type=Path)
    cli.add_argument("--prompt-text", required=True)
    cli.add_argument("--text", required=True)
    cli.add_argument("--output", required=True, type=Path)
    cli.add_argument("--speed", type=float, default=1.0)
    cli.add_argument("--steps", type=int, default=16)
    cli.add_argument("--threads", type=int, default=3)
    try:
        generate(cli.parse_args())
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"ZipVoice failed: {error}")


if __name__ == "__main__":
    main()
