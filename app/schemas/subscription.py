from pydantic import BaseModel

class Following(BaseModel):
    aid: str
    isFree: bool
    uid: int
    ucid: int
    nickName: str
    profileName: str
    verified: bool
    expired: bool = False