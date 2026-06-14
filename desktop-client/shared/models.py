from dataclasses import dataclass
from typing import Any


@dataclass
class AIData:
    ear: float
    mar: float
    head_angle: float
    frame: Any
    timestamp: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "ear": self.ear,
            "mar": self.mar,
            "head_angle": self.head_angle,
            "frame": self.frame,
            "timestamp": self.timestamp,
        }

@dataclass
class EventData:
    event_type: str
    message: str
    timestamp: float
