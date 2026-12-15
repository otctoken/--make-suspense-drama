# ZipVoice 中文配音

## 选声与验收

对白、旁白、画外音、电话、回忆和剧中录音只用本地 ZipVoice。多人戏逐人逐句合成，保留各自干声。用户否决的声音不得再用作配音或参考。不得自动调用其他语音模型或外部配音服务。

1. 先检查本剧素材和授权记录。给每个角色、独立旁白分别选择有权用于语音合成的单人干净录音，并准备逐字匹配的参考文本。可从约 5–10 秒、无音乐和混响的自然说话开始。参考音色和表演都会影响结果，优先试用接近目标情绪的录音。参考缺失时说明缺少的角色和录音，不临时换引擎。安装包的测试语音只用于自检。
2. 先用一条日常对白和一条有情绪变化的台词试听。提供原声与必要的情境效果对照。核对姓名、多音字、语气、漏字和停顿。未通过先调整参考录音、断句或语速，保留原剧本，发音调整单独记录。
3. 角色表记录参考 WAV 的路径、SHA-256、授权用途、逐字稿、ZipVoice 版本、步数、速度与验收结果。相同角色跨集沿用确认的参考。旁白如果由角色讲述，使用该角色的参考。需要重放同一句时复用确认的干声文件，避免重新采样造成变化。
4. 通过后按镜号、说话人与句号编号保存 WAV，修改时另起版本。逐句用 ffprobe 测时长，再排字幕、口型和 48 kHz 整集混音。不要仅按文字长度定帧。音效只加工副本，保留未处理的声音。

## 仓库执行

在仓库根目录运行 `bash tools/setup.sh` 安装。使用 `npm run doctor` 验证模型摘要与本地中文合成。每次推理从本地读取授权录音，不上传录音或台词。下面的录音路径和逐字稿需替换为本剧实际素材。

```bash
npm run voice -- \
  --prompt-wav "projects/剧名/assets/voices/角色/reference.wav" \
  --prompt-text "这里填写参考录音的逐字稿。" \
  --text "这里填写本次要合成的台词。" \
  --output "projects/剧名/episodes/E01/audio/E01-S001-角色-01-v1.wav"
```

使用 ZipVoice 标准版 FP32、Vocos 24 kHz 和 sherpa-onnx CPU 推理。默认 `--steps 16 --speed 1 --threads 3`。模型原生输出 24 kHz，交付文件由 FFmpeg 重采样为单声道 48 kHz PCM WAV。使用中文文本，数字用实际读法写成汉字。英文字幕单独制作。不要把测试语音或角色参考录音提交到公共仓库。

## 独立技能包

若只有技能文件，先在可写的工程根目录安装 Python 3.12、FFmpeg、curl、GNU tar、bzip2、cmp 和 sha256sum。将 SKILL_DIR 设为含 SKILL.md 的绝对目录。安装和推理均从同一工程根目录运行。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install numpy==2.2.6 sherpa-onnx==2.0.4 sherpa-onnx-core==2.0.4
bash "$SKILL_DIR/scripts/zipvoice_models.sh"
.venv/bin/python "$SKILL_DIR/scripts/zipvoice_tts.py" --help
```

独立运行时把上面命令中的 `npm run voice --` 换为 `.venv/bin/python "$SKILL_DIR/scripts/zipvoice_tts.py"`。模型位于工程根目录的 `.cache/zipvoice/`。缓存损坏时联网重新运行安装步骤。

模型来自 [k2-fsa/ZipVoice](https://github.com/k2-fsa/ZipVoice)，[推理包由 k2-fsa 发布](https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models)。标准包包含编码器、解码器和声码器。仅从另一份压缩包提取中文读音词表和对照用的 tokens.txt，安装时验证两份词元表相同，不加载蒸馏模型。
