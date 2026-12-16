from dataclasses import dataclass


@dataclass
class PipelineError(Exception):
    pass


@dataclass
class ValidationError(PipelineError):
    reason: str
    message: str
