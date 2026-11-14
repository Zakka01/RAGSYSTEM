from pydantic import BaseModel, Field


class IndexConfig(BaseModel):
    max_chunk_size: int = Field(default=2000, gt=0, le=2000)