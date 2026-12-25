from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ExtractedContent:
    """Represents extracted content from one document section."""

    section_number: int
    text: str
    section_type: str


@dataclass
class ExtractionResult:
    """Standardized result returned by every document parser."""

    filename: str
    file_type: str
    total_sections: int

    content: list[ExtractedContent] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def total_characters(self) -> int:
        """Return the total number of extracted characters."""

        return sum(
            len(section.text)
            for section in self.content
        )


class DocumentParser(ABC):
    """Abstract interface that every document parser must implement."""

    @abstractmethod
    def parse(self, file_path: str | Path) -> ExtractionResult:
        """Extract content from a document and return a standard result."""

        raise NotImplementedError