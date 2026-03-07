from pydantic import BaseModel

class TurnstileTaskRequest(BaseModel):
    page_url: str = "https://privacy.com.br/auth"
    website_key: str = "0x4AAAAAACDFv8IsPDbdsS-x"

class CreateTaskResponse(BaseModel):
    task_id: int
    error_id: int = 0
    error_description: str | None = None

class TaskResultResponse(BaseModel):
    status: str  # "processing" | "ready"
    token: str | None = None
    error_id: int = 0
    error_description: str | None = None