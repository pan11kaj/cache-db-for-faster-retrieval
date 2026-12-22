



class Encoder:

    @classmethod
    def encode_string(cls, data:str, is_bulk:bool = False)->bytes:
        if is_bulk:
            return b"$" + str(len(data)).encode('utf-8')+b"\r\n"+data.encode('utf-8') + b"\r\n"
        return b"+" + data.encode('utf-8') + b"\r\n"


print(Encoder.encode_string("PONG",True))