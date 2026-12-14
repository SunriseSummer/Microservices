// A small standalone solution to the final exercise. owner must come from authentication.
import std.sync.*

class SingleSeat {
    private let gate = Mutex()
    private var owner = ""
    private var sequence: Int64 = 0

    func reserve(user: String): Int64 {
        synchronized(gate) {
            if (user.isEmpty() || !owner.isEmpty()) { return 0 }
            sequence++
            owner = user
            return sequence
        }
    }
    func cancel(user: String, id: Int64): Bool {
        synchronized(gate) {
            if (owner.isEmpty() || owner != user || sequence != id) {
                return false
            }
            owner = ""
            return true
        }
    }
}

func check(value: Bool) {
    if (!value) { throw Exception("cancellation invariant failed") }
}
main() {
    let seat = SingleSeat()
    let first = seat.reserve("Chen")
    check(first > 0)
    check(!seat.cancel("Lin",first))
    check(seat.cancel("Chen",first))
    let second = seat.reserve("Lin")
    check(second > first)
    check(!seat.cancel("Chen",first))
    check(!seat.cancel("Lin",first))
    check(seat.reserve("Zhou") == 0)
    check(seat.cancel("Lin",second))
    let third = seat.reserve("Lin")
    check(!seat.cancel("Lin",second))
    check(seat.cancel("Lin",third))
    println("PASS: a stale cancellation cannot release a newer reservation")
}
