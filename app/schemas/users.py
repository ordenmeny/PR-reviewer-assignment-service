from pydantic import BaseModel


class UserSchema(BaseModel):
    user_id: str
    username: str
    team_name: str
    is_active: bool


class SetIsActiveRequest(BaseModel):
    user_id: str
    is_active: bool


class UserResponse(BaseModel):
    user: UserSchema

