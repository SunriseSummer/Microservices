"""Run the real Cangjie binaries over loopback. Requires two unused ports."""
import concurrent.futures as cf
from http.client import HTTPConnection
from pathlib import Path
import os, socket, subprocess, time, threading
from contextlib import contextmanager
from collections import Counter

here = Path(__file__).resolve().parent

def request(key=None, seat="A7", slow=False, method="POST", count=False):
    c = HTTPConnection("127.0.0.1", 8101 if count else 8100, timeout=5)
    try:
        headers = {"X-Seat": seat, "X-Lab-Slow": str(int(slow))}
        if key is not None:
            headers["Idempotency-Key"] = key
        c.request("GET" if count else method, "/count" if count else "/book", headers=headers)
        r = c.getresponse()
        return r.status, r.read().decode()
    finally:
        c.close()

def duplicate_header(name):
    """Send repeated header lines exactly as in the classroom example."""
    c=HTTPConnection("127.0.0.1",8100,timeout=5)
    try:
        c.putrequest("POST","/book")
        c.putheader("X-Seat","A7")
        c.putheader("Idempotency-Key","K7")
        c.putheader(name, "A8" if name=="X-Seat" else "K8")
        c.putheader("Content-Length","0")
        c.endheaders()
        response=c.getresponse()
        return response.status,response.read().decode()
    finally:
        c.close()

def check(label, got, want):
    if got != want:
        raise AssertionError((label, got, want))
    print(label.ljust(22), *got)

@contextmanager
def launch(role, port, log):
    p = subprocess.Popen([str(here/"theatre"),role], stdout=log,stderr=log)
    try:
        for _ in range(100):
            if p.poll() is not None: raise RuntimeError(role+" failed")
            try:
                with socket.create_connection(("127.0.0.1",port),0.1): break
            except OSError: time.sleep(.05)
        else: raise RuntimeError("startup timeout")
        yield p
    finally:
        p.terminate()
        try: p.wait(timeout=3)
        except subprocess.TimeoutExpired: p.kill(); p.wait()

def race(shared):
    start = threading.Barrier(32,timeout=8)
    def one(i):
        start.wait()
        return request("K7" if shared else f"r{i}", "A7" if shared else "A8")
    with cf.ThreadPoolExecutor(max_workers=32) as pool:
        return Counter(pool.map(one,range(32)))

def main():
    for port in (8100,8101):
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            s.bind(("127.0.0.1",port))
    with open(here/"runtime.log","w") as log, launch("booking",8100,log):
        with launch("inventory",8101,log):
            check("no key",request(),(400,"invalid_input"))
            check("bad seat",request("K7","A0"),(400,"invalid_input"))
            check("bad key",request("!"),(400,"invalid_input"))
            check("wrong method",request("K7",method="GET"),(405,"post_only"))
            check("duplicate seat",duplicate_header("X-Seat"),(400,"invalid_input"))
            check("duplicate key",duplicate_header("Idempotency-Key"),(400,"invalid_input"))
            check("before",request(count=True),(200,"0"))
            check("K7 A7 delay 900ms",request("K7",slow=True),(504,"unknown"))
            check("after timeout",request(count=True),(200,"1"))
            check("K7 A7 replay",request("K7"),(201,"held:A7"))
            check("K7 A8 changed",request("K7","A8"),(409,"key_mismatch"))
            check("K8 A7 other",request("K8"),(409,"taken"))
            check("K8 A7 replay",request("K8"),(409,"taken"))
            check("32 replays A7",tuple(sorted(race(True).items())),(((201,"held:A7"),32),))
            check("after replay",request(count=True),(200,"1"))
            check("32 distinct A8",tuple(sorted(race(False).items())),(((201,"held:A8"),1),((409,"taken"),31)))
            check("final",request(count=True),(200,"2"))
            time.sleep(1)
        check("no upstream",request("K7"),(502,"unknown"))
        with launch("inventory",8101,log):
            check("restart",request(count=True),(200,"0"))
    print("PASS")
if __name__ == "__main__": main()
