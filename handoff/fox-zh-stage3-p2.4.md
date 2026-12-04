# FOX-ZH-NATURAL Stage 3 · P2.4 中英文提示配对实验

## 执行入口

在能访问上一轮 AutoDL 推理环境的 Codex 中执行本文件。先读 [P2.2 交接](fox-zh-stage3-p2.2.md)、[P2.2 结果](../results/fox-zh-stage3-p2.2.md)、[P2.3 交接](fox-zh-stage3-p2.3.md)、[P2.3 结果](../results/fox-zh-stage3-p2.3.md) 和 [P2.3 稳定性表](../results/fox-zh-stage3-p2.3-stability.csv)。在上轮归档 `experiments/fox_zh_natural_stage3/P2_3_stability/` 核对 `run_p23.py`、`conditions.json`、`remote_path.txt`、`run.log`、`measure.py` 与 `run_asr.py`，并与相邻的 `P2_2_mandarin_diagnosis/` 配置核对。归档不在公开仓库源码树中。若不能找到或验证原环境、检查点和参考原件，记录具体缺项并暂停推理。

## 固定条件

- 延用 P2.3 的 T2/N2、T3/N1、T3/N2、T3/N3、T4/N2、T4/N3，各跑 43、44、45，英文与中文各 18 条，共 36 条。每次调用前单独重设相同的种子。每对交替先后顺序，并记录实际顺序。
- 沿用未微调 Fun-CosyVoice3-0.5B-2512、CosyVoice commit `074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc`、原 `REF_ZH` 即 `gentle_N10.wav`、原字节台词与标点、原文本前端、Instruct2、非流式、speed=1.0、FP16/TRT/vLLM 关闭及 P2.3 的 PCM_16 写出逻辑。逐项记录配置和版本，核对参考 WAV 与 P2.3 归档原件 SHA-256，记录所载权重的版本和 SHA-256。不要训练、替换权重或覆盖既有文件。
- 英文组直接取 `conditions.json` 的原文。两组均由原脚本追加同一个 `<|endofprompt|>`。只把传入的风格字符串换成下表中文，全文存入运行清单。

| 编号 | 中文提示 |
| --- | --- |
| N1 | 请用自然的口语普通话说话，语气温暖、轻柔、放松，像平时聊天一样。断句和句尾语调要自然。 |
| N2 | 请像以标准普通话为母语的人一样说话。声母和韵母要清晰，词汇声调和连读变调要自然，重音和停顿也要自然。 |
| N3 | 请用自然的口语普通话说话，语气温暖轻快，带一点俏皮的惊讶。断句和句尾语调要自然。 |

## 运行与验收

1. 在确认已获授权的原推理环境中，用 `mktemp -d` 建立独立的 P2.4 运行目录，将 `run_p23.py` 和 `conditions.json` 复制进去。只修改副本，将生成入口扩展为逐 T/N、逐 seed 执行 EN/ZH 两组。输出名用 `T2_N2_seed43_en.wav` / `T2_N2_seed43_zh.wav` 格式。确认运行前目标文件均不存在。使用 P2.3 相同的 Python 环境执行 `python -u run_p24.py > run.log 2>&1`，保留退出码。重跑使用新目录，并保留失败记录。
2. 原脚本的随机种子设置放在每次生成之前。额外用 `time.perf_counter()` 对从调用到完整消费生成器并将输出移到 CPU 的区间计时，秒数写入逐条清单。模型初始化和写 WAV 单独计时或排除。记录生成 WAV 秒数、样本数、采样率、SHA-256、退出状态、日志定位和错误。复跑英文基线并与 P2.3 历史时长核对，报告偏差。历史样本只作复核证据。
3. 沿用 P2.3 双 ASR（Whisper medium、Vosk small-cn-0.22）作定位，保留完整转写和时间戳。结合波形检测（-45 dBFS，至少 150 ms，记录内部低电平区间）和盲听逐条记录内容完整性、复读、英文或中文提示泄漏、异常停顿，以及脱稿或提前终止的片段和起止秒。中文泄漏也检查新增的指令语句，即使没有英文。区分 ASR 候选与实际听审，无法判断标为待复核。P2.3 的 T2/N2 seed44 复读、T3/N1 seed43 英文泄漏均是复听线索。用户反馈「音乐」听起来正常，保留该反馈及独立复听状态。
4. 汇总 18 个配对的生成耗时差和音频时长差，以及两组各类问题的计数、实际完成分母、按种子的变化与失败清单。保留条件清单、逐条 CSV、运行日志、ASR 明细、原始音频和脚本。只有生成或已记录明确失败的项目才进入实际结果，并报告未完成项。报告保存为 `results/fox-zh-stage3-p2.4.md`，其他新增产物独立归档。公开仓库只提交适合公开的报告和经核准的产物，日志先去除凭据及私密连接信息。提交到 P2.4 分支，由用户决定是否合并到 main。

## 本轮执行结果

- [结果、复现核对及候选计数](../results/fox-zh-stage3-p2.4.md)
- [36 条配对试听](../audio/fox-zh-stage3-p2.4/)
- [配对数据](../results/fox-zh-stage3-p2.4-pairs.csv) · [逐条记录](../results/fox-zh-stage3-p2.4-samples.csv)
- [ASR 事件时间点](../results/fox-zh-stage3-p2.4-events.csv) · [待填人工听审表](../results/fox-zh-stage3-p2.4-review.csv)
- [原始音频、日志及脚本 ZIP](../to-gpt/stage3_P2_4_review.zip)
