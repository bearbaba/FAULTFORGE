from genlayer import *

class FixtureGate(gl.Contract):
    owner: Address
    state: str
    commitment: str

    def __init__(self):
        self.owner = gl.message.sender_address
        self.state = "OPEN"
        self.commitment = ""

    @gl.public.write
    def seal(self, commitment: str) -> None:
        if gl.message.sender_address != self.owner:
            raise ValueError("unauthorized")
        if self.state != "OPEN":
            raise ValueError("wrong state")
        if len(commitment) != 64 or any(c not in "0123456789abcdef" for c in commitment):
            raise ValueError("invalid commitment")
        self.commitment = commitment
        self.state = "SEALED"

    @gl.public.write
    def finalize(self, commitment: str) -> None:
        if gl.message.sender_address != self.owner:
            raise ValueError("unauthorized")
        if self.state != "SEALED" or self.commitment != commitment:
            raise ValueError("invalid finalization")
        self.state = "FINALIZED"

    @gl.public.view
    def status(self) -> str:
        return self.state
