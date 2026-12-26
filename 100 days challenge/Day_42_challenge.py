"""Day 42 — asyncio basics: ek saath kai kaam (await/async)

Cloud mein zyada kaam "waiting" wala hota hai: API call, file upload, DB query.
Aisa kaam ek ke baad ek karne mein time waste hota hai. asyncio se saare
waiting wale kaam ek saath chal jaate hain (concurrently).

Chalao: python Day42_challenge.py
"""

import asyncio
import time


# ---------------- 1) Coroutine: async def se banta hai ----------------
async def say_after(delay: float, message: str) -> str:
    """delay seconds wait karo, phir message return karo."""
    await asyncio.sleep(delay)         # await = yahan ruko, par CPU free
    print(f"   {message} ({delay}s baad)")
    return message


async def main():
    print("1) Ek ke baad ek (sequential):")
    start = time.perf_counter()
    await say_after(0.2, "pehla")
    await say_after(0.2, "doosra")
    print(f"   sequential time: {time.perf_counter() - start:.2f}s")

    # ---------------- 2) gather: saath saath ----------------
    print("\n2) Saath saath (concurrent):")
    start = time.perf_counter()
    results = await asyncio.gather(
        say_after(0.2, "task A"),
        say_after(0.2, "task B"),
        say_after(0.2, "task C"),
    )
    print(f"   concurrent time: {time.perf_counter() - start:.2f}s  <- 0.6s nahi, 0.2s")
    print("   results:", results)

    # ---------------- 3) create_task: background mein shuru ----------------
    print("\n3) create_task:")
    t1 = asyncio.create_task(say_after(0.1, "background 1"))
    t2 = asyncio.create_task(say_after(0.1, "background 2"))
    print("   tasks bana diye, ab wait karte hain")
    print("   await t1:", await t1)
    print("   await t2:", await t2)

    # ---------------- 4) Timeout ----------------
    print("\n4) Timeout:")
    try:
        await asyncio.wait_for(say_after(1.0, "slow kaam"), timeout=0.2)
    except asyncio.TimeoutError:
        print("   timeout: 0.2s mein kaam nahi hua — aage badh gaye")

    # ---------------- 5) Error handling ----------------
    print("\n5) Error handling (gather):")

    async def fetch(name: str, delay: float, fail: bool = False) -> str:
        await asyncio.sleep(delay)
        if fail:
            raise RuntimeError(f"{name} fail hua")
        return f"{name} ka data"

    results = await asyncio.gather(
        fetch("users", 0.1),
        fetch("posts", 0.1, fail=True),
        fetch("orders", 0.1),
        return_exceptions=True,            # error ko result ki tarah wapas do
    )
    for r in results:
        print("  ", "ERROR:" + str(r) if isinstance(r, Exception) else r)

    # ---------------- 6) Asli use: 5 "uploads" ek saath ----------------
    print("\n6) 5 uploads ek saath:")

    async def upload_file(name: str, size_mb: float) -> str:
        await asyncio.sleep(0.05)                  # network ka wait
        print(f"   uploaded {name} ({size_mb} MB)")
        return name

    files = [("sales.csv", 2.5), ("logs.txt", 1.2), ("image.png", 0.8),
             ("report.pdf", 4.0), ("data.json", 0.3)]

    start = time.perf_counter()
    done = await asyncio.gather(*(upload_file(n, s) for n, s in files))
    print(f"   {len(done)} files done in {time.perf_counter() - start:.2f}s")

    # ---------------- 7) Semaphore: ek saath sirf 2 kaam ----------------
    print("\n7) Semaphore (max 2 ek saath — rate limit ke liye):")
    limit = asyncio.Semaphore(2)

    async def limited(name: str):
        async with limit:
            print(f"   shuru {name}")
            await asyncio.sleep(0.1)
            print(f"   khatam {name}")

    start = time.perf_counter()
    await asyncio.gather(*(limited(f"job{i}") for i in range(4)))
    print(f"   time: {time.perf_counter() - start:.2f}s (2 batches x 0.1s)")

    # ---------------- 8) Kab async, kab nahi ----------------
    print("""
8) Kab async use karein:
   HAAN : network calls (API, S3), DB queries, file/IO jo wait karta hai
   NAHI : heavy maths / CPU kaam -> multiprocessing ya threads
          (async CPU ko tez nahi karta, sirf waiting ko overlap karta hai)
""")


# ---------------- 9) Chalane ka tarika ----------------
# asyncio.run() sirf ek baar, top level par.
if __name__ == "__main__":
    asyncio.run(main())

    print("""================ YAAD RAKHO ================
1. async def se coroutine banti hai — call karne se chalti NAHI, await par chalti hai
2. await asyncio.sleep(1) = wait karo par CPU free (time.sleep nahi — wo sab rok deta hai)
3. asyncio.gather() = kai coroutines saath (3 x 0.2s = 0.2s, 0.6s nahi)
4. asyncio.create_task() = background mein shuru, baad mein await
5. asyncio.wait_for(coro, timeout=0.2) = timeout
6. gather(..., return_exceptions=True) = ek fail ho to baaki na rukein
7. Semaphore(n) = ek saath sirf n kaam (rate limit / memory control)
8. await sirf async def ke andar; asyncio.run() sirf ek baar top level par
============================================
""")
