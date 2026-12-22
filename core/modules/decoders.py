import re

from core.modules.cmd import Command, CommandExecutor
from core.modules.utils import ByteIncompleteError


class Decoder:
    _CRLF = b"\r\n"
    def read_simple_string(self, data: str) -> tuple[str, int]:
        """
        used for the simpoole resp string
        """
        end_index = data.find('\r\n')
        data = data[1:end_index] # O(n)
        return data, len(data) + 3

    def read_integer(self, data: str) -> tuple[int, int]:
        end_index = data.find('\r\n')
        data = data[1:end_index]  # O(n)
        return int(data), len(data) + 3

    def read_bulk_string(self, data: str) -> tuple[str | None, int]:
        # grab the second index
        i = 1 # the index of the string not the value

        while i < len(data):
            if data[i] == '\r':
                break
            i += 1

        length = int(data[1:i])
        i = i + 2

        if length == -1:
            return None, i

        if length < -1:
            raise ValueError("Invalid Bulk String length")

        if len(data) < i + length + 2:
            raise ValueError("Incomplete Bulk String")

        value = data[i:i + length]

        if data[i + length:i + length + 2] != '\r\n':
            raise ValueError("Invalid Bulk String terminator")

        return value, i + length + 2

    # M ary Digital data
    def read_array(self, data: str) -> tuple[list | None, int]:
        # grab the number of elements:
        i = 1
        len_of_array = ""

        while i < len(data):
            if data[i] == '\r':
                break
            len_of_array += data[i]
            i += 1

        i += 2
        len_of_array = int(len_of_array)

        if len_of_array == -1:
            return None, i

        if len_of_array < -1:
            raise ValueError("Invalid Array length")

        result = []

        for _ in range(len_of_array):

            if i >= len(data):
                raise ValueError("Incomplete Array")

            if data[i] == '+':

                value, consumed = self.read_simple_string(data[i:])

            elif data[i] == ':':
                value, consumed = self.read_integer(data[i:])

            elif data[i] == '$':
                value, consumed = self.read_bulk_string(data[i:])

            elif data[i] == '*':
                value, consumed = self.read_array(data[i:])

            else:
                raise ValueError("Unknown RESP type")

            result.append(value)

            # Move to the next RESP element
            i += consumed

        return result, i

    def read_line(self, data_buffer:bytes, position:int)->tuple[bytes, int]:
        """
        this function will return the bytes of data and the first position of the next stream
        for eg;
        byte_stream = b":234\r\n"
        return 234, 6; the return value
        """
        end_index_of_crlf  = data_buffer.find(self._CRLF, position)
        if end_index_of_crlf == -1:
            raise ByteIncompleteError
        return data_buffer[position:end_index_of_crlf], end_index_of_crlf+2

    def parse_byte(self, data_buffer:bytes, position:int = 0):
        if len(data_buffer) <= position:
            raise ByteIncompleteError("Invalid Byte Received")

        prefix = data_buffer[position:position+1]
        line, position = self.read_line(data_buffer, position+1)

        if prefix == b"+":
            return line.decode("utf-8"), position
        elif prefix == b":":
            return int(line), position
        elif prefix == b"-":
            return Exception("Invalid Byte Received"), position
        elif prefix == b"$":
            n = int(line)
            if n == -1:
                return None, position
            if len(data_buffer)< position+2+n:
                raise ByteIncompleteError
            return data_buffer[position:position+n].decode('utf-8'), position+2+n
        elif prefix == b"*":
            n = int(line)
            if n == -1:
                return None, position
            items = []
            for _ in range(n):
                value, position = self.parse_byte(data_buffer, position)
                items.append(value)
            return items, position
        raise ValueError(f"Unknown Resp Type {repr(prefix)}")

    def respond(self, command:Command):
        """
        returns the result of the command issued
        """
        return CommandExecutor.execute(command)


if __name__ == "__main__":
    x = b"helloworld"
    print(x[1:3])
    # print(Decoder().read_array("*3\r\n:100\r\n+OK\r\n$3\r\nGET\r\n"))