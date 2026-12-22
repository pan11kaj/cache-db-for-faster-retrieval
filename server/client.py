import socket


ADDRESS = (socket.gethostbyname(socket.gethostname()), 6370)

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(ADDRESS)
FORMAT = 'utf-8'
HEADER_LENGTH = 1024
def send_message(message:str):
    message = message.encode(FORMAT)
    client.send(message)
import time
def main():
    while True:
        m = "*1\r\n$4\r\nPING\r\n"
        send_message(m)

        time.sleep(1)
        # break
if __name__ == "__main__":
    main()