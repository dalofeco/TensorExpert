import asyncio
import json
import ssl
import logging
from tornado.websocket import websocket_connect
from tornado.httpclient import HTTPRequest
from tornado.httpclient import AsyncHTTPClient

SSL_CONTEXT = ssl.SSLContext()
SSL_CONTEXT.check_hostname = False
SSL_CONTEXT.verify_mode = ssl.CERT_NONE

async def start_client(url, subscribe_msg=None):

    client = AsyncHTTPClient()
    subscribe_req = HTTPRequest(url, method="POST")
    subscribe_msg = await client.fetch(url, method="POST", ssl_options=SSL_CONTEXT, allow_nonstandard_methods=True)

    print(subscribe_msg)
    print(subscribe_msg.body)
    return

    req = HTTPRequest(url)
    conn = await websocket_connect(req, ping_interval=5)
    
    if subscribe_msg:
        await conn.write_message(json.dumps(subscribe_msg))

    i = 0
    while i < 20:
        msg = await asyncio.wait_for(conn.read_message(), timeout=60)
        if msg is None:
            conn.close()
            break
        print(f"Recieved message: {msg}")
        i+=1
    conn.close()



event_loop = asyncio.get_event_loop()
event_loop.run_until_complete(start_client("https://api.kucoin.com/api/v1/bullet-public"))

