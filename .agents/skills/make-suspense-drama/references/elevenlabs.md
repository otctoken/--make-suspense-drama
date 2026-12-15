# ElevenLabs 中文配音

对白、旁白、画外音、电话、回忆和剧中录音全部通过 ElevenLabs 合成。只使用有权用于本剧的声线。不能复用用户否决的声音。缺少密钥、声线不可用、额度不足或请求失败时，保留台词表，报告原因并暂停配音。不得自动改用其他服务、模型或本地引擎。

## 配置与隐私

- 用户在云环境中设置运行时环境变量 `ELEVENLABS_API_KEY`，密钥需要语音合成权限。列出账号声线另需 Voices 读取权限。不要让用户把密钥发到聊天里。禁止把密钥写入项目文件、镜头参数、命令行或日志。
- 运行时需能通过 HTTPS 访问 `api.elevenlabs.io`。每次仅发送要合成的一句中文、选定声线和必要合成参数。不要上传整个剧本、素材包或参考录音。请求可能按账号设置留存，并消耗账号额度。超时后先核对用量，不自动重复提交。
- 在仓库根运行 `npm run doctor` 检查本地工具和密钥是否存在。自检不联网、不验证账号、不消耗配音额度。独立使用技能需要 Python 3.10+、FFmpeg 和 FFprobe，不需要 Python 第三方包。

## 选声与验收

1. 检查本剧已有声线表。首次使用时运行 `npm run voice -- --list-voices`，按角色年龄、语气和普通话表现选取账号可用声线。已有明确授权的 voice_id 可直接使用。查询不会生成语音。
2. 逐人逐句合成。每人先试听日常与情绪变化各一句，提供干声和必要的情境效果对照。核对姓名、多音字、语气、漏字、停顿与句尾。调整发音时保留原剧本和字幕原文，单列实际合成文本。声线通过后才制作整集配音。
3. 在本剧 assets 下记录每个角色、独立旁白的 voice_id、model_id、授权用途、语气设置、样音路径和验收状态。跨集沿用已确认的组合。角色兼任旁白时沿用该角色声线。同一句重放要复用已验收的干声文件。磁带、电话和无线电效果只加工副本。
4. WAV 文件名包含镜号、角色、句号编号与版本。逐句用 ffprobe 实测时长，再排口型、双语字幕与 48 kHz 整集混音。英文字幕单独制作，不进入中文语音请求。

## 命令

以下示例使用已选的 voice_id。将占位值替换为账号中的真实 ID。第二条命令会在线生成语音。

```bash
npm run voice -- --list-voices
npm run voice -- --voice-id "<voice_id>" --model-id eleven_v3 \
  --text "灯塔呼叫货船。" \
  --output "projects/剧名/episodes/E01/audio/E01-S001-角色-01-v1.wav"
```

若不希望台词出现在命令行，可用 `--text -` 从标准输入读取一条台词。独立技能包中将 `npm run voice --` 换为 `python3 "$SKILL_DIR/scripts/elevenlabs_tts.py"`，SKILL_DIR 为含 SKILL.md 的目录。

默认使用支持普通话的 `eleven_v3`，语言为 `zh`。也可在选声时显式指定 `--model-id eleven_multilingual_v2`，该模型根据中文文本识别语言。脚本请求 44.1 kHz、128 kbps MP3，由 FFmpeg 转为单声道 48 kHz、16 位 PCM WAV。已有文件不覆盖，修改时另存新版本。

参考 [语音合成接口](https://elevenlabs.io/docs/api-reference/text-to-speech/convert)、[账号声线查询](https://elevenlabs.io/docs/api-reference/voices/search) 和 [模型说明](https://elevenlabs.io/docs/overview/models)。
