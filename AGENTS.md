# 悬疑短漫剧工作区

- 制作、修订或检查漫剧时读取仓库内的 `.agents/skills/make-suspense-drama/SKILL.md` 及相关 references。若有同名个人版本，以本仓库文件为准。用户只要求策划时，不提前生图或渲染。
- 首次正式制作前运行 `npm run doctor`。安装由环境的 `bash tools/setup.sh` 完成。缺依赖且任务阶段离线时，说明如何重跑环境安装，不把临时静音片当配音版。
- 每部剧使用 `projects/<剧名>/`。读本剧 progress.md，按已验收进度继续，禁止跨剧混用。项目内使用 assets、episodes、shots、renders 子目录。把剧本、素材版本、授权范围、配音时间轴和审核状态留在本剧目录。视频通过可用的文件交付渠道交付，不依赖临时缓存续作。
- 在仓库根运行 `bash tools/drama.sh <剧名> init` 创建本剧配置。后续使用 `bash tools/drama.sh <剧名> status E01` 等命令。该入口将工作目录切到本剧，支持技能中的所有连续性命令及 render。已初始化的项目勿重复 init。每次生成或编辑图片前登记。全剧 100 次，无单集上限，用户可要求取消。禁止视频模型。
- 使用仓库自带的 motion.mjs 与 render.mjs，渲染模块是项目内可信代码。整集音频、图片和输出路径相对本剧根，JS 的 import 相对模块所在目录。角色对白、旁白、画外音和录音台词只用 ElevenLabs。先读 `.agents/skills/make-suspense-drama/references/elevenlabs.md`，从仓库根运行 `npm run voice -- ...`。密钥只读运行时环境变量 ELEVENLABS_API_KEY。仅向 ElevenLabs 发送本次合成的台词和必要参数，不发送整部剧本和参考录音。禁止自动切换引擎或复用被否决的声线。图片工具不可用时使用已有原画和程序绘制，说明缺口。
- 逐镜验收，不增加独立动作样片环节。切换任务前保留可复现的源码和进度。未提交的临时文件可能丢失。不要提交凭据、依赖目录或缓存。
