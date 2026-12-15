# 课后阅读与课堂提问

| 章节 | 推荐材料 | 带着问题阅读 |
|---|---|---|
| 跑通两个微服务 | [领域分析与微服务边界](https://learn.microsoft.com/en-us/azure/architecture/microservices/model/domain-analysis) | 哪条必须立即成立的业务规则决定数据所有权？ |
| 设计契约和框架 | [RFC 9110 HTTP 语义](https://www.rfc-editor.org/rfc/rfc9110.html) · [AWS 关于幂等接口的设计](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | 为什么重复 POST 的结果取决于应用层约定？ |
| 设计契约和框架 | [仓颉 1.0.6](https://cangjie-lang.cn/download/1.0.6) · [stdx HTTP 源码及文档](https://gitcode.com/Cangjie/cangjie_stdx/tree/v1.0.6.1/doc/libs_stdx/net/http) · [NaiveToolkit](https://gitcode.com/zhangyin_gitcode/naivetoolkit) | 服务代码中哪些部分适合抽到框架，哪些应该留给业务？ |
| 幂等与并发 | [PostgreSQL 的 INSERT 和冲突处理](https://www.postgresql.org/docs/current/sql-insert.html) | 多个实例同时写入，谁裁定座位的唯一归属？ |
| 故障实验室 | [超时、重试、退避与抖动](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | 预算快用完时，再等一次的价值有多大？ |
| 跨进程保存承诺 | [事务发件箱](https://microservices.io/patterns/data/transactional-outbox.html) · [幂等消费者](https://microservices.io/post/microservices/patterns/2020/10/16/idempotent-consumer.html) · [Saga](https://microservices.io/patterns/data/saga.html) | 如果发送完成后、确认写回前进程停止，谁会看到两次投递？ |
| 让服务在云上运行 | [Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/) · [探针](https://kubernetes.io/docs/concepts/workloads/pods/probes/) · [OpenTelemetry 上下文传播](https://opentelemetry.io/docs/concepts/context-propagation/) · [对象级授权](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/) | 什么故障能通过重启恢复？为什么追踪标识不能用来授权？ |
| 发布与验收 | [制定服务水平目标](https://sre.google/workbook/implementing-slos/) · [金丝雀发布](https://sre.google/workbook/canarying-releases/) · [并行变更](https://martinfowler.com/bliki/ParallelChange.html) | 新版只接 5% 的流量时，怎么评估局部回归？ |

## 对照 NaiveToolkit 阅读课堂框架

NaiveToolkit 将依赖注入、校验、日志、健康检查和领域基础设施拆成可组合的组件。课程选择在 stdx.net.http 上实现一小层适配代码，便于看清真实请求从哪里进入、什么时候调用业务函数、错误如何返回。下面是职责对照，课堂样例没有依赖或移植这些第三方库。

| 课堂实现 | 可对照的组件 | 更换实现时要保留什么 |
|---|---|---|
| 启动函数创建对象，闭包捕获依赖 | naiveioc | 明确生命周期，避免每个请求重建客户端 |
| bind 统一检查请求 | naiveguardclauses、naivevalidation | 同一份输入只能有一种解释 |
| Reply 与状态码映射 | naiveserviceresult | 业务冲突、未知结果和本地过载分开处理 |
| 记录路由和状态 | naivelogger | 排除敏感字段，生产补充关联标识与耗时 |
| 就绪、存活与启动检查的设计 | naivehealthcheck | 明确各自失败时平台应该采取的动作 |

## 三道延伸题

1. 有效操作键只保留一天，离线手机三天后才重试。此时旧键可能重新变成新键。比较保留订单号、拒绝过期请求和提供查单接口三种做法的成本。
2. 把库存回包前的等待移进互斥锁内部。测量另一个座位的延迟分布。通过控制变量区分排队等待、网络读取和数据库执行时间。
3. 新旧版本各有不同用户群。旧版有十万请求，新版只有十个。分别给出观察指标、继续抽样的条件、暂停放量的条件和回滚后核对数据的办法。
