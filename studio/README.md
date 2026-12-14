# 重建影片

在 Linux x86-64 上使用 Python 3.12、FFmpeg 7.1、ffprobe 和 Noto CJK 的宋体与黑体字库。Debian 可使用 fonts-noto-cjk。拉丁字型随项目分发，各自的 OFL 授权在 fonts 目录中。

```bash
cd studio
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash make-film.sh
```

建议准备 3 GB 临时空间。脚本会清理之前的 work/partNN.mp4，重建音轨、镜头和章节，完整解码后再替换 film 目录下的影片。工作文件在 studio/work。正常重建使用已保存的云扬配音和词级标记，无需联网调用语音服务。系统字库、音视频库和编码器的版本会影响字形与产物散列。

## 改稿与分镜

- [script.txt](script.txt) 按播放顺序排列。空行分镜，章节标题以井号开头，每镜由一行元数据和四段旁白构成。连接池复盘沿用独立素材编号 41，播出时插在第 22 镜后面。
- [voice.py](voice.py) 选择 zh-CN-YunyangNeural，语速调慢 3%。改词后，可按服务使用条件单独运行 `python3 voice.py`。该步骤会把改动的台词发给在线语音服务。已有素材按文本散列复用，服务可用性和音色可能变化。
- [score.py](score.py) 将词界对齐到字幕与镜头，合成片头、章节和片尾的提示音及和声，输出 48 kHz 双声道母带。按句核对时，注意脚本中的口语数字和画面中的数字写法。
- [art.py](art.py) 用 Skia 绘制剧场、票据、机房、时间轴、并发实验和代码批注。代码页直接按文件名及行号读取 lab/src，日志页读取 lab/verified.txt。变更源码后请重新核对镜头字段及高亮范围。
- [render.py](render.py) 在 24 Hz 编辑时间线上对关键变化密集采样，静态讲解段减少重复帧，输出可变帧率 H.264。镜头编号按素材 ID，非播放顺序。先运行 `python3 score.py`，再运行 `python3 render.py preview 1 41` 可得到每个镜头的四张检查图。
- [finish.py](finish.py) 检查每个片段的时间基、配音采样数与字幕范围，写入八章目录，解码整部影片并生成校验文件。

原始配音为合成男声。片中图形由程序绘制，音乐与提示音由振荡器、包络和延时合成。各图示中的时间预算、延迟样本和发布比例用于课堂计算。以实验目录的断言输出为实际运行证据。
