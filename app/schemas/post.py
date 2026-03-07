from pydantic import BaseModel


class MediaUrl(BaseModel):
    mediaId: str
    type: str
    url: str
    postId: str
    publishedDate: str

class MediaPageResponse(BaseModel):
    page: int
    total: int
    hasMore: bool
    items: list[MediaUrl]

class MediaCount(BaseModel):
    total: int
    photos: int
    videos: int
    paid: int