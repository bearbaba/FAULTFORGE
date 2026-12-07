# v0.2.16
# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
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
            raise gl.vm.UserError("unauthorized")
        if self.state != "OPEN":
            raise gl.vm.UserError("wrong state")
        if len(commitment) != 64 or any(c not in "0123456789abcdef" for c in commitment):
            raise gl.vm.UserError("invalid commitment")
        self.commitment = commitment
        self.state = "SEALED"

    @gl.public.write
    def finalize(self, commitment: str) -> None:
        if gl.message.sender_address != self.owner:
            raise gl.vm.UserError("unauthorized")
        if self.state != "SEALED" or self.commitment != commitment:
            raise gl.vm.UserError("invalid finalization")
        self.state = "FINALIZED"

    @gl.public.view
    def status(self) -> str:
        return self.state
