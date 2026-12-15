# 仓颉微服务开发 · 从一次请求到独立发布

[![订票服务与库存服务](film/cover.jpg)](https://raw.githubusercontent.com/SunriseSummer/Microservices/microservices-first/film/Preview.mp4)

**[看前 75 秒](https://raw.githubusercontent.com/SunriseSummer/Microservices/microservices-first/film/Preview.mp4)**　·　**[下载完整课程](https://raw.githubusercontent.com/SunriseSummer/Microservices/microservices-first/film/Microservices.mp4)**　·　[一页看懂系统](notes/map.md)　·　[逐句讲稿与源码](notes/transcript.md)　·　[实验手册](lab/README.md)　·　[中文字幕](film/Microservices.zh-CN.srt)

两个独立进程，一次预订。订票入口在 8100 端口接收请求，库存服务在 8101 端口决定座位归属。把库存停掉，订票进程还活着，为什么客户已经买不了票？

这个分支从调用链入手。开场约 30 秒出现第一段仓颉源码。先顺着一次请求走完两个进程，再回头看框架怎样统一路由、校验和响应。适合掌握仓颉基础、初次学习微服务和云端开发的读者。

**21 分 51 秒 · 1080p · 24 帧/秒 · 云扬普通话配音 · 7 章**。预览连续截取开头两个分镜，保留原速和停顿。完整视频内嵌章节和中文字幕，另有 [28 个分镜的时间索引](film/chapters.txt)。

## 开头三分钟，看代码走一遍

| 时间 | 观察点 | 去哪里看 |
|---|---|---|
| 00:00 | 两个端口代表两个服务进程。只停库存，入口返回 502 | [调用链实验](lab/path_test.py) |
| 00:33 | 启动时创建客户端，闭包复用它。服务循环开始后才处理请求 | [Main.cj · booking](lab/src/Main.cj#L50-L58) |
| 01:15 | 订票服务接到请求后转为调用方，把操作键和座号传给库存 | [Main.cj · forward](lab/src/Main.cj#L5-L31) |
| 01:55 | 先写入，再延迟回包。查询走单独的路由 | [Main.cj · inventory](lab/src/Main.cj#L33-L48) |
| 02:35 | 用四次请求对照 HTTP 结果与占座数 | [画面使用的实验数据](lab/evidence.json) |

## 带着故障看系统

| 起点 | 本章要解决的问题 | 可以验证的判断 |
|---|---|---|
| 00:00 | 怎样划分服务边界 | 重启订票入口，库存中的占座和回执仍在 |
| 02:35 | 哪些职责交给框架 | 缺失或重复的请求头会在进入业务之前被拒绝 |
| 05:23 | 怎样保证幂等与并发正确 | 同一个操作键只能代表一份确定的申请 |
| 08:29 | 超时、连接池和重试怎样相互影响 | 32 份成功答复可以只对应一次占座 |
| 11:46 | 进程重启或消息重投会丢什么 | 一次业务更新和待发记录同进退，重复投递只记一次 |
| 15:06 | 服务上云后怎样判断健康和性能 | 嵌套调用要扣除重叠时间，优先找关键路径 |
| 18:30 | 怎样安全演进和验收 | 总体超时率 0.29% 的背后，新旧组可能相差 10 倍 |

## 在本机跟做

按[环境说明](lab/README.md)配置仓颉 1.0.6 和 stdx 1.0.6.1，在仓库根目录运行下列命令。

```bash
cd lab
bash check.sh
cjc exercise.cj -o exercise
./exercise
```

先看 [path_test.py](lab/path_test.py) 对照入口重启和库存停机，再看 [verify.py](lab/verify.py) 同时放行 32 个线程。代码演示从实际源码读取。课堂框架在 [Kit.cj](lab/src/Kit.cj)，库存决策在 [Ledger.cj](lab/src/Ledger.cj)，[组件对照表](notes/reading.md)说明与 NaiveToolkit 的关系。

**实验范围**　仓颉服务以本机回环地址通信，库存保存在进程内。另用 [SQLite 实验](lab/outbox.py) 验证事务和消息重投。课程中的支付补偿、服务发现、探针、分布式追踪与发布是设计推演，未部署真实云集群。

[制作与重建](studio/README.md)　·　[核验记录](notes/verification.md)　·　[课堂提问与阅读](notes/reading.md)　·　[第二版对照](https://github.com/SunriseSummer/Microservices/releases/tag/v2.0.0)
