from typing import Any
from pydantic import BaseModel

import datetime


class Actor(BaseModel):
    id: int
    login: str
    display_login: str
    gravatar_id: str
    url: str
    avatar_url: str


class Repo(BaseModel):
    id: int
    name: str
    url: str


class Author(BaseModel):
    name: str
    email: str


class Commit(BaseModel):
    sha: str
    url: str
    author: Author
    message: str
    distinct: bool


class PushEventPayload(BaseModel):
    ref: str
    head: str
    size: int
    before: str
    commits: list[Commit]
    push_id: int
    distinct_size: int
    repository_id: int


class PushEventData(BaseModel):
    id: str
    repo: Repo
    type: str
    actor: Actor
    public: bool
    payload: PushEventPayload
    created_at: datetime.datetime


class PushEvent(BaseModel):
    id: int
    data: PushEventData


class PushEventResponse(BaseModel):
    message: str
    data: PushEvent | list[PushEvent]
