from pydantic import BaseModel

class SearchRequest(BaseModel):
    budget: int
    location: str
    purpose: str
    size: str