from pydantic import BaseModel, Field


class TeamMemberSchema(BaseModel):
    user_id: str
    username: str
    is_active: bool = Field(serialization_alias="is_active")


class TeamSchema(BaseModel):
    team_name: str
    members: list[TeamMemberSchema]


class TeamResponse(BaseModel):
    team: TeamSchema

