from typing import Optional
from dataclasses import dataclass

@dataclass
class UserState:
    selected_language: Optional[str] = None
    selected_format: Optional[str] = None

    def reset(self):
        self.selected_language = None
        self.selected_format = None

class ConversionStats:
    def __init__(self):
        self.total_conversions = 0
        self.successful_conversions = 0
        self.failed_conversions = 0

    def add_success(self):
        self.total_conversions += 1
        self.successful_conversions += 1

    def add_failure(self):
        self.total_conversions += 1
        self.failed_conversions += 1