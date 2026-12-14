# 仙狐中文配音 · 真人普通话输入对照

2026-12-14

前一轮听审指出，部分口音在中文合成阶段已经出现。本次直接将普通话真人录音送入 q02，检查音色转换是否引入新的咬字问题。保留温柔 FT1 100%、日常 FT1 35%、俏皮④与 q02。未改动默认权重，RVC 停止。

## 来源与流程

[OpenSLR 33 · AISHELL-1](https://www.openslr.org/33/) 的许可为 Apache 2.0。本次从 [ModelEvolution 镜像的固定版本](https://huggingface.co/datasets/ModelEvolution/AISHELL_1/tree/81d91b4a613e945238889b0235e0c5ca5c46161e/data_aishell) 取 wav/S0002.tar.gz，文字核对 transcript/aishell_transcript_v0.8.txt。三条为同一说话人的连续编号，独立转换。

原录 16 kHz，直接使用 Fun-CosyVoice3-0.5B-2512 的 inference_vc。完整 10 秒 q02，seed 42，非流式，speed=1，输出 24 kHz。各段试听文件单独以恒定增益匹配 −23 LUFS，不加外置呼吸或配乐。

|文件末四位|原录秒数|转换秒数|听审重点|
|---|---:|---:|---|
|0314|5.605125|5.600|只需、显示屏|
|0315|3.604|3.600|自己、喜欢、饮料|
|0316|5.521|5.520|制作、实时、收到|

六段响度实测均为 −23.0 LUFS，最高真峰值 −5.4 dBTP。单条时长变化最多 5.125 毫秒。时长和响度不能验证口音。尚待对比听审。同一说话人的朗读样本也不足以推断对话表演能力。

## 复现

在装好 CosyVoice 及其依赖、可用 FFmpeg 的环境下，从本目录运行。准备已获授权的 10 秒音色参考。替换参考后无法逐样本复现本次输出。测试目录应为空，脚本会覆盖同名产物。

```sh
python aishell_vc.py --archive /path/to/S0002.tar.gz --model /path/to/Fun-CosyVoice3-0.5B-2512 --reference /path/to/reference.wav
python compare.py
```

打开生成的 index.html 或 compare.wav，每组先原录再转换。report.json 记录本轮输入哈希和时长。此提交仅含代码及实验记录，音频与权重保留在本地。
