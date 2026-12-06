from dataclasses import dataclass


@dataclass(frozen=True)
class TemplateSpec:
    title: str
    headers: tuple
    example: tuple
    required: str
    notes: tuple
