#!/usr/bin/env bash
# Run from the project root. Download only during setup, never during synthesis.
set -euo pipefail
mkdir -p .cache/zipvoice
cd .cache/zipvoice
model=sherpa-onnx-zipvoice-zh-en-emilia
vocab=sherpa-onnx-zipvoice-distill-int8-zh-en-emilia
url=https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models

verify() {
  sha256sum --check --status <<HASHES
85e9b4c4a23e1464070fc72701d21a84b5df55aa182db3e5a24a33bed6cb831f  $model/text_encoder.onnx
fb57eff934f18082f9e8af8bc217b2ec296d2ea763ad3f2907a7486ef51f7712  $model/fm_decoder.onnx
bcb3b970e384161c4d634f0bb9e999ff1c471b34c9bc0b1049a5014065ed3cc0  $model/vocos_24khz.onnx
ce98c1afc5f7a20c2484dffdd68a1fff0a4a2cc707328833750c4476c37cdbda  $model/tokens.txt
9de2f93c7f8d693c0fd9a9e50ed28527f1af7f0fd601722bc2ccbbc8dd97f87e  $model/prompt.wav
c94b049d970e971acdc2a7e5e7b23ca594222a9d640e417c711f2ad1e7bb7d46  $vocab/lexicon.txt
HASHES
}

if verify 2>/dev/null; then
  echo 'ZipVoice model files verified'
  exit 0
fi
if [[ ${1:-} == --check ]]; then
  echo 'ZipVoice model files missing or invalid. Run bash tools/setup.sh' >&2
  exit 1
fi

tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
fetch() {
  local package=$1 hash=$2
  shift 2
  curl --fail --location --retry 3 --proto '=https' --output "$tmp/model.tar.bz2" "$url/$package.tar.bz2"
  echo "$hash  $tmp/model.tar.bz2" | sha256sum -c -
  tar -xjf "$tmp/model.tar.bz2" -C "$tmp" "$@"
}
fetch "$model" 098feeb0566875751eb8776b87060b9889b32b17d3649504e4514ce2b6a85100 \
  "$model"/{tokens.txt,text_encoder.onnx,fm_decoder.onnx,vocos_24khz.onnx,prompt.wav}
# The original bundle predates sherpa-onnx 2. Use only the newer Chinese
# pronunciation dictionary, and check that the two token sets are identical.
fetch "$vocab" 77219c8b40f4ee8d73a7f902305ff6c1128ef9b54461c41b4ca6ed890b6c2803 \
  "$vocab"/{lexicon.txt,tokens.txt}
cmp "$tmp/$model/tokens.txt" "$tmp/$vocab/tokens.txt"
(cd "$tmp" && verify)
for name in "$model" "$vocab"; do
  mkdir -p "$name"
  mv "$tmp/$name/"* "$name/"
done
verify
