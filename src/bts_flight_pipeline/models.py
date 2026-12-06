from dataclasses import dataclass

@dataclass(frozen=True)
class PipelineResult:
    read: int
    rejected: int
    skipped: int
    loaded: int
    elapsed: float
    
@dataclass(frozen=True)
class DatabaseSettings:
    user: str
    password: str
    host: str
    port: int
    name: str