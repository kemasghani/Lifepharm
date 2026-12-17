# CONNECT proxy for Playwright (proxy=http://127.0.0.1:8899): one shared slow downlink plus latency; small buffers so HTTP/2 priorities still apply. Use: await slow_proxy.serve()
import asyncio,time,socket
RATE=200000; LAT=0.075; CH=2800
class Link:
    def __init__(s): s.t=0
    async def take(s,n):
        now=time.monotonic(); s.t=max(s.t,now)+n/RATE; d=s.t-now
        if d>0: await asyncio.sleep(d)
link=Link()
async def pump(r,w,down):
    q=asyncio.Queue(8)
    async def out():
        while True:
            x=await q.get()
            if x is None: break
            t,d=x; dt=t-time.monotonic()
            if dt>0: await asyncio.sleep(dt)
            w.write(d); await w.drain()
        try: w.write_eof()
        except Exception: pass
    o=asyncio.create_task(out())
    try:
        while True:
            d=await r.read(CH if down else 65536)
            if not d: break
            if down: await link.take(len(d))
            await q.put((time.monotonic()+LAT,d))
    except Exception: pass
    await q.put(None)
    try: await o
    except Exception: pass
async def h(r,w):
    try:
        l=(await r.readline()).decode().split()
        while (await r.readline()).strip(): pass
        if l[0]!='CONNECT': w.close(); return
        H,P=l[1].rsplit(':',1); s=socket.socket(socket.AF_INET); s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,16384); s.setblocking(False)
        a=(await asyncio.get_running_loop().getaddrinfo(H,int(P),family=socket.AF_INET,type=socket.SOCK_STREAM))[0][4]; await asyncio.sleep(2*LAT)
        await asyncio.get_running_loop().sock_connect(s,a); R,W=await asyncio.open_connection(sock=s,limit=8192)
        w.write(b'HTTP/1.1 200 OK\r\n\r\n'); await w.drain(); await asyncio.gather(pump(r,W,False),pump(R,w,True))
    except Exception: pass
    finally:
        try: w.close()
        except Exception: pass
async def serve(): return await asyncio.start_server(h,'127.0.0.1',8899)
