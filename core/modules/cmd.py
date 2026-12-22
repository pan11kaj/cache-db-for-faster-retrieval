
"""
FOLLOW the capital letter sequence
"""
class Command:
    def __init__(self, command: str, params: list |None = None):
        self.cmd =  command.upper()
        self.arguments = params


class CommandExecutor:


    @classmethod
    def execute(cls, command:Command)->bytes |Exception:
        if command.cmd == "PING":
            return cls._ping_test(command.arguments)
        return b"command not found"

    @staticmethod
    def _ping_test(argument:list)->bytes|Exception:
        if len(argument) ==1:
            return argument[0]
        elif len(argument) > 1:
            return ValueError("Invalid Argument for PING expected to be atmost 1")
        return b"PONG"