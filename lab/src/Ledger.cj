package theatre
import std.collection.*
import std.sync.*

struct Reply {
    let code: UInt16
    let text: String
    init(code: UInt16, text: String) {
        this.code = code
        this.text = text
    }
}

class Ledger {
    private let gate = Mutex()
    private let seats = HashSet<String>()
    private let receipts = HashMap<String, (String, Reply)>()

    func hold(key: String, seat: String): Reply {
        synchronized(gate) {
            if (let Some((old, result)) <- receipts.get(key)) {
                if (old != seat) {
                    return Reply(409, "key_mismatch")
                }
                return result
            }
            let won = seats.add(seat)
            let result = if (won) {
                Reply(201, "held:" + seat)
            } else {
                Reply(409, "taken")
            }
            receipts[key] = (seat, result)
            return result
        }
    }

    func count(): Int64 {
        synchronized(gate) {
            return seats.size
        }
    }
}
