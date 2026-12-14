package theatre
import stdx.net.http.*

func valid(key: String): Bool {
    if (key.size < 1 || key.size > 48) {
        return false
    }
    for (x in key.toArray()) {
        let digit = x >= b'0' && x <= b'9'
        let lower = x >= b'a' && x <= b'z'
        let upper = x >= b'A' && x <= b'Z'
        if (!(digit || lower || upper || x == b'-')) {
            return false
        }
    }
    return true
}

// A deliberately small adapter shared by the two processes.
func bind(server: Server, path: String,
          action: (String, String, Bool) -> Reply) {
    server.distributor.register(path, FuncHandler({ ctx =>
        let request = ctx.request
        let h = request.headers
        let key = h.getFirst("Idempotency-Key") ?? ""
        let seat = h.getFirst("X-Seat") ?? ""
        let slow = h.getFirst("X-Lab-Slow") == Some("1")
        let answer = if (request.method != "POST") {
            ctx.responseBuilder.header("Allow", "POST")
            Reply(405, "post_only")
        } else if (!valid(key) || h.get("Idempotency-Key").size != 1 ||
                   h.get("X-Seat").size != 1 || (seat != "A7" && seat != "A8")) {
            Reply(400, "invalid_input")
        } else {
            action(key, seat, slow)
        }
        ctx.responseBuilder.status(answer.code).body(answer.text)
        println("route=${path} status=${answer.code}")
    }))
}
