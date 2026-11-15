from pydantic import BaseModel, ConfigDict


class FlexibleModel(BaseModel):
    """Accept extra keys so request bodies can match live Supabase columns."""

    model_config = ConfigDict(extra="allow")


class MessageResponse(BaseModel):
    detail: str


class DeleteResponse(BaseModel):
    id: str
    deleted: bool = True
