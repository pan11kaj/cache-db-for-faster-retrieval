import asyncio

async def handle(r, w):
    print("CONNECT", w.get_extra_info("peername"))
    while True:
        data = await r.read(1024)
        print("RAW", data)
        if not data:
            break
        w.write(b"+PONG\r\n")
        await w.drain()
    w.close()

async def main():
    s = await asyncio.start_server(handle, "0.0.0.0", 6380)
    print("listening", [x.getsockname() for x in s.sockets])
    async with s:
        await s.serve_forever()

asyncio.run(main())