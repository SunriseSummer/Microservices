# 最后一个座位 · 仓颉微服务开发

[![月桂剧场开票了](film/cover.jpg)](https://github.com/SunriseSummer/Microservices/releases/download/v2.0.0/Preview.mp4)

**[看 2 分 13 秒预览](https://github.com/SunriseSummer/Microservices/releases/download/v2.0.0/Preview.mp4)**　·　**[下载完整课程](https://github.com/SunriseSummer/Microservices/releases/download/v2.0.0/Microservices.mp4)**　·　[工程与实验](https://github.com/SunriseSummer/Microservices/releases/download/v2.0.0/Microservices-Source.zip)　·　[逐句讲稿](notes/transcript.md)　·　[实验手册](lab/README.md)　·　[延伸阅读](notes/reading.md)

小林想买月桂剧场的七号座。手机转了几圈，弹出两个字「超时」。你会让他再按一次吗？

把时间倒回去。第一次，让申请在抵达库存之前丢失。第二次，让库存先占座，再弄丢回执。手机上看见的字完全相同，座位簿里却有两种答案。接下来，用仓颉写两个 HTTP 服务，亲手制造第二种情形。

这堂课面向会写仓颉程序、第一次接触微服务和云端开发的学习者。第二版全长 **25 分 29 秒**，1080p，24 帧每秒，微软云扬普通话合成配音，八章导航，画面带中文字幕。另附 [321 条 SRT 字幕](film/Microservices.zh-CN.srt) 和 [32 段分镜索引](film/chapters.txt)。

## 带着问题看

| 起点 | 章节 | 暂停时可以试一试 |
|---|---|---|
| 00:00 | 谁能确认一张票 | 画两条路径，让顾客都看到超时，库存却得到不同结果。 |
| 02:46 | 从请求到框架 | 给一张申请单填上名字，区分资源、操作和一次传输。 |
| 05:50 | 读懂运行中的仓颉 | 找到闭包被登记的位置。第一份请求到达时，谁来调用它？ |
| 08:57 | 幂等与并发 | 把两个线程的读写交错排开，找出第一处可能超卖的地方。 |
| 12:04 | 故障实验室 | 库存延迟 900 毫秒回包，入口只等 300 毫秒。此刻查询会读到几？ |
| 15:21 | 跨进程保存承诺 | 在写完业务、发出事件、记下确认三个位置分别模拟中断。 |
| 18:41 | 让服务在云上运行 | 把耗时条对齐。把并行查询加速一倍，能省出几毫秒？ |
| 22:05 | 发布与验收 | 总体超时率只有 0.29%，为什么还要暂停放量？ |

## 三个可以复现的推断

1. **超时只能说明等待结束。** 运行 [实验手册](lab/README.md) 里的 `bash check.sh`。在 504 后独立查询，已占用数是 1。拿原键申请原座位，读到原先的成功回执。改为别的座位又会怎样？
2. **先数答复，再数成交。** 32 个线程重放同一请求，得到 32 份成功答复，座位仍只占一个。32 个不同操作争下一个座位，只有一份成功。对照 [Ledger.cj](lab/src/Ledger.cj) 和 [实测输出](lab/verified.txt)。13:41 的连接池排查来自第一版制作期间的一次故障，[连续 20 轮记录](lab/regression.txt)对应本机调高连接上限后的结果。
3. **同一个人也会买回同一个座位。** 23:46 开始的练习让一次旧取消晚到。先写出能暴露问题的操作顺序，再看[仓颉参考解](lab/exercise.cj)，验证新预订仍然有效。

## 实验范围

仓颉 1.0.6 和 stdx 1.0.6.1 构建两个本机进程。课堂框架用 [Kit.cj](lab/src/Kit.cj) 统一接入、校验与响应，再由 [Main.cj](lab/src/Main.cj) 组装业务。组件职责参考 [NaiveToolkit](https://gitcode.com/zhangyin_gitcode/naivetoolkit)，详见[对照说明](notes/reading.md)。样例只使用内存保存占座和回执，重启库存会清空记录。

[SQLite 实验](lab/outbox.py) 单独用 Python 标准库验证事务回滚、重开数据库、唯一约束和重复投递。它与仓颉服务分别运行。支付补偿、服务发现、探针、追踪与灰度发布通过动画推演，未接入真实支付或线上集群。

## 重建或改编

[制作说明](studio/README.md) 包含配音、绘图、混音和编码方式。[版本核验](notes/verification.md) 说明怎样比对实际视频帧、源码和实验输出。完整克隆后，在 film 目录运行 `sha256sum -c SHA256SUMS` 核对影片、预览、字幕和封面。下载工程压缩包可跳过两个成片文件，所有原始配音和重建脚本都包含在内。

[第二版发布页](https://github.com/SunriseSummer/Microservices/releases/tag/v2.0.0)　·　[保留的第一版](https://github.com/SunriseSummer/Microservices/releases/tag/v1.0.0)
