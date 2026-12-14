package theatre
import std.net.SocketTimeoutException
import stdx.net.http.*

func forward(client: Client, key: String, seat: String, slow: Bool): Reply {
    let req = HttpRequestBuilder()
        .url("http://127.0.0.1:8101/hold")
        .post()
        .header("Idempotency-Key", key)
        .header("X-Seat", seat)
        .header("X-Lab-Slow", if (slow) { "1" } else { "0" })
        .readTimeout(Duration.millisecond * 300)
        .build()
    try {
        let rsp = client.send(req)
        let buf = Array<UInt8>(256, repeat: 0)
        var body = ""
        while (true) {
            let n = rsp.body.read(buf)
            if (n == 0) { break }
            body += String.fromUtf8(buf.slice(0, n))
        }
        return Reply(rsp.status, body)
    } catch (e: HttpTimeoutException) {
        return Reply(504, "unknown")
    } catch (e: SocketTimeoutException) {
        return Reply(504, "unknown")
    } catch (e: Exception) {
        return Reply(502, "unknown")
    }
}

func inventory() {
    let book = Ledger()
    let server = ServerBuilder()
        .addr("127.0.0.1").port(8101).build()
    bind(server, "/hold", { key, seat, slow =>
        let result = book.hold(key, seat)
        if (slow) {
            sleep(Duration.millisecond * 900)
        }
        result
    })
    server.distributor.register("/count", FuncHandler({ ctx =>
        ctx.responseBuilder.body(book.count().toString())
    }))
    server.serve()
}

func booking() {
    let client = ClientBuilder().poolSize(40).build()
    let server = ServerBuilder()
        .addr("127.0.0.1").port(8100).build()
    bind(server, "/book", { key, seat, slow =>
        forward(client, key, seat, slow)
    })
    server.serve()
}

main(args: Array<String>) {
    if (args.size == 1 && args[0] == "inventory") {
        inventory()
    } else if (args.size == 1 && args[0] == "booking") {
        booking()
    } else {
        println("usage: theatre inventory | booking")
    }
}
