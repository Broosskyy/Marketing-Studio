# Passes connections on to the server with delay, jitter and one stall of a second.
# python3 dev/slow_line.py LISTEN TARGET MS JITTER STALL_AT
import asyncio,random,sys,time
listen,target,ms,jitter,stall=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
born=time.time()
async def pipe(r,w):
    q=asyncio.Queue()
    async def out():
        last=0
        while True:
            due,data=await q.get()
            if data is None: w.close(); return
            due=max(due,last); last=due
            await asyncio.sleep(max(0,due-time.time()))
            try: w.write(data); await w.drain()
            except Exception: return
    task=asyncio.create_task(out())
    try:
        while True:
            data=await r.read(65536)
            now=time.time(); due=now+(ms+random.uniform(-jitter,jitter))/1000
            if stall and born+stall<now<born+stall+1.0: due=born+stall+1.0
            await q.put((due,data or None))
            if not data: break
    except Exception: await q.put((0,None))
    await task
async def one(r,w):
    try: r2,w2=await asyncio.open_connection("127.0.0.1",target)
    except Exception: w.close(); return
    import socket
    for x in (w,w2): x.get_extra_info("socket").setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
    await asyncio.gather(pipe(r,w2),pipe(r2,w))
async def main():
    async with await asyncio.start_server(one,"127.0.0.1",listen) as s: await s.serve_forever()
asyncio.run(main())
