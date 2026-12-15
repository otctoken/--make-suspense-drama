# 悬疑短漫剧 · Codex Cloud 工程

本工程使用静态原画、逐帧 Canvas、关节计算与 FFmpeg。无需 GPU、视频模型或单独安装个人技能。新项目默认全剧共享 100 次生图请求，单集不限。技能可在用户明确要求时取消总上限。生成服务自身的额度仍然适用。

## 一次性配置

1. 解压后把本目录**里面的全部内容**提交至 GitHub。仓库首页应直接看到 `AGENTS.md`、`package.json`、`tools/`、`.agents/` 和 `.gitignore`。确认隐藏文件夹已上传。不要只上传 ZIP。建议使用私有仓库保存未发布剧本。
2. 在 [Codex 环境设置](https://chatgpt.com/codex/settings/environments) 连接该仓库并创建环境。使用默认 Universal Linux 镜像，建议 Node.js 24、Python 3.12。选择自定义安装，工作目录为仓库根。
3. **Setup script** 填写下面这行。

```bash
bash tools/setup.sh
```

4. **Maintenance script** 建议填写下面这行。恢复缓存时会先做离线检查，失败才重装。依赖或运行时变更后若缓存不兼容，重置环境缓存。

```bash
bash tools/maintain.sh
```

5. 保存并运行环境安装。日志末尾应出现 `PASS`。如果缺少 .agents，先修复上传。出现下载错误时检查安装阶段能否访问 Ubuntu 软件源和 npm。自定义镜像需要 apt 安装权限或预装系统包。不要把上面两行放进同一个安装框。

## 开始制作

把剧本放入 `projects/灯塔/剧本.md`，或在任务里提供。可以直接发送以下内容。

> $make-suspense-drama 使用本仓库技能，读取 projects/灯塔/剧本.md，先核对人物动机、时间线和线索，完成分集方案后等我验收。暂不生图。

如果没有技能选择器，让 Codex 直接读取 `.agents/skills/make-suspense-drama/SKILL.md`。同名个人技能可能同时出现。本工程不包含示例剧、原画或录音。需根据剧本编写各镜头的 draw 函数。环境安装只测试工具，不制作正式镜头。

## 运行依赖

| 组件 | 安装位置与用途 |
|---|---|
| Bash、Node.js 20+、npm、Python 3.10+ | 使用云镜像自带运行时。推荐与测试环境一致，选 Node 24 和 Python 3.12 |
| FFmpeg、FFprobe、libx264、AAC | 缺失时通过 apt 安装 ffmpeg。用于合成、编码、时长检测 |
| fontconfig、fonts-noto-cjk | 缺失时由 apt 安装。字幕使用 Noto Sans CJK SC |
| @napi-rs/canvas 0.1.100 | npm ci 按 package-lock.json 安装本地绘图引擎及平台二进制包 |
| Python 标准库 | 预算登记、素材快照和接戏检查 |
| ElevenLabs API | 统一合成中文角色对白、旁白、画外音和剧中录音，FFmpeg 转换为单声道 48 kHz PCM WAV |

## 中文配音

在云环境中手动设置任务运行时环境变量 `ELEVENLABS_API_KEY`，并允许访问 `api.elevenlabs.io`。不要在仓库、命令行或聊天中粘贴密钥。密钥需有语音合成权限。若使用 `npm run voice -- --list-voices` 查看可用声线，还需 Voices 读取权限。

配音默认使用 ElevenLabs 的 `eleven_v3`，逐句发送中文台词，可能产生费用。先按角色和旁白选声，试听通过后固定 voice_id 与模型。密钥缺失或接口失败时暂停配音，禁止自动切换引擎。使用 `npm run voice -- --help` 查看参数。详见[技能中的配音流程和示例](.agents/skills/make-suspense-drama/references/elevenlabs.md)。

## 命令速查

在仓库根运行，第一次初始化每部剧一次即可。

```bash
npm run doctor
bash tools/drama.sh 灯塔 init
bash tools/drama.sh 灯塔 status E01
```

初始化会创建本剧目录和 image-policy.json。将 series 设为 null 可取消全剧上限，设为 0 可禁用生图。保留已有登记。其余命令见 [连续性说明](.agents/skills/make-suspense-drama/references/continuity.md)，将说明中的 C 替换为 `bash tools/drama.sh 灯塔`。

写好镜头模块后运行 `bash tools/drama.sh 灯塔 render shots/S001.mjs renders/S001-v1.mp4`。输出文件必须是新路径。模块接口见 [镜头与声音](.agents/skills/make-suspense-drama/references/direction.md)。使用包装脚本无需复制渲染器。在 shots 下导入动作库可用 `../../../.agents/skills/make-suspense-drama/scripts/motion.mjs`。

自检使用临时素材验证关节计算、字体安装、预算默认值、30 帧视频和 48 kHz AAC 音频，完成后自动清理。配音自检只检查命令入口和密钥是否存在。安装、维护和自检不会调用 ElevenLabs。运行 `npm test` 可额外使用模拟响应测试配音和 WAV 转换。renders 和 tmp 目录默认忽略，请单独保存成片。跨任务继续时确保源码、进度和授权素材已保存在持久位置。

[云环境文档](https://developers.openai.com/codex/cloud/environments/) · [仓库技能文档](https://developers.openai.com/codex/skills/)
