#!/usr/bin/env -S uv run --quiet --script
# recipe: whisper-transcript
# input:  a 16 kHz mono 16-bit WAV of speech, for media with no captions at all (ffmpeg makes it: see the docstring)
# output: one "[m:ss] text" line per recognised segment on stdout; progress and notes on stderr
# needs:  uv (resolves faster-whisper + numpy from the inline block); the first run downloads the model (small.en, ~460 MB)
# usage:  uv run tools/recipes/whisper-transcript.py <file.wav> [--model small.en] [--language en] [--threads N]

# /// script
# requires-python = ">=3.10"
# dependencies = ["faster-whisper>=1.1", "numpy"]
# ///
"""Transcribe speech locally with faster-whisper, when there are no captions to pull.

Captions come first, always: `yt-transcript.py` pulls a video's own text, and when the
host refuses that request the captions still exist, so the next step is the user pasting
the transcript panel (`yt-transcript.py --panel`), not this recipe. Whisper is for media
that has no captions at all: a recording, a podcast file, a video with none. The
mozak-ingestion-toolchain page owns that order.

Make the input with ffmpeg (yt-dlp first if the media is online):

    yt-dlp -x --audio-format wav -o "raw/<slug>.%(ext)s" "<url>"
    ffmpeg -i raw/<slug>.wav -vn -ac 1 -ar 16000 -c:a pcm_s16le raw/<slug>-16k.wav

The gotcha this recipe encapsulates: it decodes the WAV itself with the stdlib `wave`
module and hands faster-whisper a float32 array. Given a path, faster-whisper decodes
through PyAV, and a PyAV wheel rejected the `metadata_errors` argument faster-whisper
passes it (seen 2026-12-06 with faster-whisper 1.2.1), so the path route can fail for
reasons unrelated to the audio. Defaults: `small.en` with int8 weights on the CPU, which
needs no GPU and runs well ahead of real time (a 40-second clip took about 3 s, model
load included, when tested on 2026-12-07); `vad_filter` skips silence, where Whisper
otherwise tends to invent text.

The model download is a tool fetch into the Hugging Face cache, like uv resolving the
packages, not content acquisition. The transcript goes to stdout; the recipe never writes
into the graph, and ASR misspells names and terms, so check them against the source.
"""

import argparse
import sys
import wave
from pathlib import Path

RATE, CHANNELS, WIDTH = 16000, 1, 2
FFMPEG = "ffmpeg -i <input> -vn -ac 1 -ar 16000 -c:a pcm_s16le <output>.wav"


def wav_problem(channels: int, rate: int, width: int):
    """None when the WAV is what the model takes, else the reason and the fix."""
    if (channels, rate, width) == (CHANNELS, RATE, WIDTH):
        return None
    return (f"the WAV is {channels} channel(s), {rate} Hz, {8 * width}-bit; the model takes "
            f"mono, 16 kHz, 16-bit. Convert it first:\n    {FFMPEG}")


def read_wav(path: Path) -> bytes:
    """The raw PCM frames of a conforming WAV; exits with the ffmpeg line otherwise."""
    try:
        with wave.open(str(path), "rb") as w:
            problem = wav_problem(w.getnchannels(), w.getframerate(), w.getsampwidth())
            if problem:
                sys.exit(f"error: {path}: {problem}")
            return w.readframes(w.getnframes())
    except (wave.Error, EOFError) as e:
        sys.exit(f"error: {path} is not a PCM WAV ({e}). Convert it first:\n    {FFMPEG}")


def stamp(seconds: float) -> str:
    """Seconds -> "m:ss", or "h:mm:ss" from an hour on (floored, like a player's clock)."""
    t = int(seconds)
    h, rest = divmod(t, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def line(start: float, text: str) -> str:
    return f"[{stamp(start)}] {' '.join(text.split())}"


def _need():
    try:
        import numpy
        from faster_whisper import WhisperModel
        return numpy, WhisperModel
    except ImportError:
        sys.exit("error: faster-whisper or numpy unavailable. Run this recipe with uv:\n"
                 "    uv run tools/recipes/whisper-transcript.py <file.wav>\n"
                 "  or use the venv fallback in tools/recipes/README.md (the packages are listed "
                 "in this file's /// script block).")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wav", type=Path, help="16 kHz mono 16-bit WAV (see above for the ffmpeg line)")
    ap.add_argument("--model", default="small.en",
                    help="faster-whisper model name (default small.en; a name without .en is "
                         "multilingual and slower)")
    ap.add_argument("--language", help="language code for a multilingual model (default: detect)")
    ap.add_argument("--threads", type=int, default=0,
                    help="CPU threads (default 0: faster-whisper's own choice)")
    args = ap.parse_args()

    frames = read_wav(args.wav)          # validate before the heavy imports and the model load
    numpy, WhisperModel = _need()
    audio = numpy.frombuffer(frames, dtype="<i2").astype(numpy.float32) / 32768.0
    print(f"note: {len(audio) / RATE / 60:.1f} min of audio; loading {args.model} "
          "(the first run downloads it).", file=sys.stderr)
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=args.threads)
    segments, info = model.transcribe(audio, language=args.language, vad_filter=True)
    print(f"note: language {info.language} ({info.language_probability:.2f}).", file=sys.stderr)
    n = 0
    for seg in segments:                 # a generator: lines appear as the model goes
        if seg.text.strip():
            print(line(seg.start, seg.text), flush=True)
            n += 1
    print(f"note: {n} segment(s). ASR misspells names and terms: check them against the "
          "source before capturing.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
