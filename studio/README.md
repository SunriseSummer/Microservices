# 重建《仓颉微服务开发》

本分支有 28 个分镜，每镜 10 个旁白单元。图形、文字、声效、字幕和章节共用一份时间表。剪辑和成片均为 24 帧每秒，母带按每帧 2,000 个采样对齐。

## 开始

使用 Linux x86-64、Python 3.12、FFmpeg 7.1、ffprobe、Noto CJK 宋体与黑体。Debian 的 fonts-noto-cjk 提供对应字库，默认路径见 [art.py](art.py)。可选用 libyuv 加速颜色转换，找不到时使用 PyAV。拉丁字体及各自的 OFL 授权文件在 fonts 目录。建议预留 3 GB 临时空间。

```bash
cd studio
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash make-film.sh
python3 audit.py
```

重建使用仓库中的云扬录音和逐词时间标记，无需访问合成服务。运行脚本会清除 studio/work 中上一次的分镜视频，重建音轨、章节、成片、预览和讲稿。更换字体、图形库、颜色转换库或编码器后，输出散列可能改变。

## 如何改一段讲解

1. 在 [script.txt](script.txt) 找到分镜。每块第一行为分镜类型和标题，随后十行旁白。章节的第一块另有一行井号标题。配音文本用中文读数，屏幕图形保留状态码和单位。
2. 需要新录音时，按服务使用条件运行 `python3 voice.py`。它将有改动的台词发给在线语音服务，使用 zh-CN-YunyangNeural，语速 +1%。[voice.py](voice.py) 按文本、音色和语速的散列复用其余音频。服务可用性和合成效果可能变化。
3. 运行 `python3 score.py`。词级标记与台词核对后生成字幕、起音帧、章节和 48 kHz 双声道混音。拨弦、和声与纸张声用振荡器、滤波、延迟和包络生成。长句可拆为两条字幕，画面仍按所在单元推进。
4. 用 [art.py](art.py) 修改图形。每个单元有一个 0 到 1 的进度值，驱动申请单移动、状态切换、指针和高亮。代码页从 lab/src 和 lab/exercise.cj 读取原文。开场与四次请求使用 [evidence.json](../lab/evidence.json) 中的实测结果。修改源码后要重新编译运行，检查 CODE 表中的行号、讲解和重点范围。
5. 运行 `python3 render.py preview 14 18`，查看 work/plate14.jpg 至 work/plate18.jpg。每张图含十个采样画面。检查过渡与停顿还要播放视频。单独运行 build 会复用已有片段，正式出片用 make-film.sh 全量重建。
6. [finish.py](finish.py) 核对每镜时长、采样总数、字幕区间和章节起点，复用或编码 AAC，再合成 H.264 影片并完整解码。[extras.py](extras.py) 从正片开头连续截取两段作为预览，生成可跳转到高亮代码行的讲稿和 SHA-256 清单。[audit.py](audit.py) 对照 280 个起音点后的画帧，并统计教学区域的近静止区间。

修改分镜总数或顺序时，还需同步更新编号分派、章节分组、预览选段和核验脚本。播放顺序与绘图编号分别保存在时间表中的 i 和 viz。二者通过 voice.py 的 ILLUSTRATIONS 列表关联。
