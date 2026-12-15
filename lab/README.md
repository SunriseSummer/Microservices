# 实验手册 · 从一次请求到独立发布

## 1　准备运行环境

已验证的组合为 Linux x86-64、仓颉 1.0.6 cjnative、stdx 1.0.6.1 的动态库、Python 3。选择 [仓颉下载页](https://cangjie-lang.cn/download/1.0.6) 中的 Linux x64 包和 [stdx 对应版本](https://gitcode.com/Cangjie/cangjie_stdx/releases/download/v1.0.6.1/cangjie-stdx-linux-x64-1.0.6.1.zip)。先按官方指南装好编译器依赖。以下命令假定两个压缩包已放在本目录，使用 Bash。

```bash
mkdir -p "$HOME/.local/share/theatre-lab"
root="$HOME/.local/share/theatre-lab"
tar -xzf cangjie-sdk-linux-x64-1.0.6.tar.gz -C "$root"
echo "e39f618c546fbd4b268a1d2011b91a9cd71c5c4beb0c91d25dc74fb731aeb194  cangjie-stdx-linux-x64-1.0.6.1.zip" | sha256sum -c -
unzip -q cangjie-stdx-linux-x64-1.0.6.1.zip -d "$root"
source "$root/cangjie/envsetup.sh"
export STDX="$root/linux_x86_64_cjnative/dynamic/stdx"
export LD_LIBRARY_PATH="$STDX:${LD_LIBRARY_PATH:-}"
cjc -v
bash check.sh
```

本次在 Linux x86-64 以 [stdx v1.0.6.1 源码](https://github.com/cangjielanguage/cangjie_stdx/tree/v1.0.6.1)构建动态库，设置 NO_ASPECTCJ=1 跳过课程未使用的编译器插件。使用源码构建时，将 STDX 指向安装产物 target/linux_x86_64_cjnative/dynamic/stdx。更多构建信息见[核验记录](../notes/verification.md)。

每次打开新终端需要重新加载 SDK 的环境脚本和上述路径变量。若已安装工具链，直接让 STDX 指向包含 libstdx.net.http.so 的绝对目录即可。测试须能绑定本机 8100 和 8101。不要同时启动手工实验与自动测试。

## 2　先猜，再运行

运行 [check.sh](check.sh) 会构建三个仓颉源文件，然后分别执行 [调用链实验](path_test.py)、[HTTP 测试](verify.py) 和 [独立 SQLite 实验](outbox.py)。三组测试各打印一次 PASS。[verified.txt](verified.txt) 是本次构建及断言输出。测试结束时只回收本次启动的子进程，临时数据库会自动清理。

| 操作 | 预期现象 | 怎样解释 |
|---|---|---|
| 不传操作键或传未知座号 | 400，计数 0 | 先检查输入，再进业务 |
| 重复传入 X-Seat 或 Idempotency-Key | 400，计数 0 | 消除同一字段的多种解释 |
| K7 申请 A7，延迟回包 | 504，计数 1 | 超时没有撤销占座 |
| K7 再次申请 A7 | 201，held:A7 | 原回执重放 |
| K7 改成申请 A8 | 409，key_mismatch | 旧键不能代表新的业务意图 |
| K8 申请 A7 | 409，taken | 别的申请已经占用了该座位 |
| 32 个线程重放 K7 | 32 份成功答复，计数 1 | 读同一份回执 |
| 32 个新键争 A8 | 1 份成功，31 份冲突，计数 2 | 座位归属只有一个 |
| 停掉库存，随后重启 | 停机时 502，重启后计数 0 | 进程内状态不能跨重启保存 |

### 复现视频的两个实验

先看 [path_test.py](path_test.py)。第一轮先预订，单独重启订票入口，重新提交时得到原结果。再停掉库存，请求将得到 502。第二轮从空库存重新开始，连续提交表中的四笔请求，每笔之后都独立核对计数。普通运行自动对照 [evidence.json](evidence.json)。只有需要改动教学数据时，才运行 `python3 path_test.py --record` 并重新渲染对应镜头。

### 手工复现

在 lab 目录执行。脚本里的故障头仅供回环实验。请求只发送头部，响应使用简短的 ASCII 文本，便于直接对照课堂画面。

```bash
bash build.sh
./theatre inventory > inventory.log 2>&1 & inventory_pid=$!
./theatre booking > booking.log 2>&1 & booking_pid=$!
sleep 1
curl -i -X POST http://127.0.0.1:8100/book -H 'Idempotency-Key: K7' -H 'X-Seat: A7' -H 'X-Lab-Slow: 1'
curl -i http://127.0.0.1:8101/count
curl -i -X POST http://127.0.0.1:8100/book -H 'Idempotency-Key: K7' -H 'X-Seat: A7'
curl -i -X POST http://127.0.0.1:8100/book -H 'Idempotency-Key: K7' -H 'X-Seat: A8'
curl -i -X POST http://127.0.0.1:8100/book -H 'Idempotency-Key: K8' -H 'X-Seat: A7'
curl -i http://127.0.0.1:8101/count
kill "$booking_pid" "$inventory_pid"
```

第一条请求的延迟由库存进程在占座返回后注入。若并发量高或宿主机资源不足，三百毫秒并不构成稳定的时限。可以用测试日志核对机器状态。发生 502 时先查下游进程和连接池，看到 504 则要考虑结果未知。原键重试仅在回执仍存在、请求内容不变且操作作用域相同的条件下可靠。

## 3　为什么出现过九个 502

制作时用默认客户端反复运行同键并发实验。有一轮收到了 23 个 201 和 9 个 502。临时输出异常后，9 个异常均是 `HttpException: Too many connections to the same server!`。触发条件与调度、连接复用和下游响应速度有关，并非每次并发都会失败。

[stdx 1.0.6.1 的 ClientBuilder](https://gitcode.com/Cangjie/cangjie_stdx/blob/v1.0.6.1/src/stdx/net/http/client.cj) 默认把同一目标的 HTTP/1.1 连接池设为 10。[连接分配逻辑](https://gitcode.com/Cangjie/cangjie_stdx/blob/v1.0.6.1/src/stdx/net/http/http_client1_1.cj) 在连接不足的特定分支抛出上述异常。项目将池上限显式设为 40，覆盖这组 32 并发的本机实验。修正后，连续 20 轮完整 HTTP 回归通过。可在构建并导出环境变量后执行以下命令。

```bash
for j in {1..20}; do python3 verify.py || break; done
```

生产容量应以全部副本合计的下游并发、尾延迟和资源预算来定。池耗尽应单独分类和计量。实验中的通用异常映射为 502 是简化处理。上线前应区分本地过载、下游错误和未知故障，并配合有界排队、限流和故障隔离。

## 4　从本地事务走向可靠事件

[outbox.py](outbox.py) 是单独的 Python 标准库实验，未接入仓颉库存进程。

1. 在插入占座行之后、写入待发事件之前抛异常。两张表一起回滚。
2. 重试正常事务，尝试重复占座。唯一约束拒绝第二个持有者。关闭数据库再打开，可见一份占座和一个事件。
3. 把事件交给另一个 SQLite 文件中的消费者。第一次成功后故意跳过发送确认，再发一次。收件箱编号唯一，业务计数只增加一次。

它区分了生产方本地事务和消费方本地事务。课堂只验证可回滚的数据库写入。邮件、扣款等外部操作需要独立的幂等和对账方案。

## 5　课后题参考解

先用自己的代码测试小陈取消、小林重订、旧取消迟到的顺序，再查看 [exercise.cj](exercise.cj)。同一用户买回同一座位也要发放新编号。下面的仓颉解答演示一个座位的状态保护，调用方身份由上层提供。

```bash
cjc exercise.cj -o exercise
./exercise
```

这里重复取消返回 false，表示本次没有释放座位。若 API 要保证返回相同取消回执，还要为取消命令保存独立的幂等记录。练习中的序号在重启后重置，不能直接用作跨进程的全局编号。

## 6　边界与限制

单场次、两个固定座位、单一可信测试用户、无支付、无自动过期。示例未实现认证、持久化回执、TLS、消息代理、集群探针和自动发布。回执集合未设上限。客户端只接收本实验产生的短 ASCII 答复。扩展为通用服务前应限制响应长度，按完整编码序列解码，加上端到端时限、结构化错误、身份隔离、记录保留期和容量测试。绝不能把延迟开关或计数接口暴露在公网。
