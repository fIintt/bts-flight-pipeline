from dataclasses import dataclass


@dataclass(frozen=True)
class DatabaseSettings:
    user: str
    password: str
    host: str
    port: int
    name: str

@dataclass
class ValidationError(Exception):
    type: str
    message: str