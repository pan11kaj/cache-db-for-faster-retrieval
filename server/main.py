import socket
import threading
import asyncio

from core.modules.cmd import Command, CommandExecutor
from core.modules.decoders import Decoder
from core.modules.decoders import ByteIncompleteError
import logging
PORT = 6370

SERVER = "0.0.0.0"
ADDRESS = (SERVER, PORT)
log = logging.getLogger("SERVER")
CHUNK_SIZE = 4
print("[Server Ready] Waiting for connection on port "+str(PORT))


# check the incoming stream of bytes from the communication channel
# def receive_byte_stream_from_client(conn:socket.socket,connection:bool):
#     """
#     this function will return all the data sent by the client
#     """
#     stream = bytearray()
#     _data = []
#     while True:
#         data = conn.recv(CHUNK_SIZE)
#         if not data:
#             break
#         stream.extend(data)
#         while stream:
#             try:
#                 value, used = decoder.parse_byte(bytes(stream))
#                 _data.append(value)
#             except ByteIncompleteError as err:
#                 break
#             del stream[:used]
#     return _data
#

async def receive_byte_stream_from_client(reader:asyncio.StreamReader,writer:asyncio.StreamWriter):
    addr = writer.get_extra_info("peername")
    print("Connected by: "+str(addr))
    stream_data = bytearray()
    decoder = Decoder()
    received = []
    try:
        while True:
            data = await reader.read(CHUNK_SIZE)  # yields to the loop while waiting
            if not data:
                break
            stream_data.extend(data)

            # parse as many complete messages as are in the buffer
            while stream_data:
                try:
                    value, used = decoder.parse_byte(bytes(stream_data))
                    # print(value)
                except ByteIncompleteError:
                    break  # wait for more bytes
                del stream_data[:used]
                _command = Command(value[0], value[1:])
                response = CommandExecutor.execute(_command)
                print(response)
    except (ConnectionResetError, ConnectionAbortedError):
        log.warning("Connection reset by %s", addr)
    except Exception:
        log.exception("Error while handling %s", addr)
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
        log.info("Disconnected: %s", addr)

async def main():
    server = await asyncio.start_server(receive_byte_stream_from_client, SERVER, PORT)
    log.info("[Server Ready] Waiting for connections on port %s", PORT)
    async with server:
        await server.serve_forever()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("[Server Ready] Exiting")
        exit()
