from typing import Literal

from pydantic import BaseModel, Field
from pydantic_extra_types.domain import DomainStr


class Auth(BaseModel):
    username: str
    password_hash: str


class CloudflareRequestParameters(BaseModel):
    dns_record_id: str
    zone_id: str
    ttl: int = Field(default=3600)
    type: Literal["A"] = Field(default="A")
    proxied: bool
    private_routing: bool


class ConfigFile(BaseModel):
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"]
    domain_whitelist: list[DomainStr] = Field(default_factory=list)
    auth: list[Auth] = Field(default_factory=list)
    request_parameters: CloudflareRequestParameters
