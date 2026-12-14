from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:

    model: str = ""
    max_steps: int = 80
    max_tokens_total: int = 4_000_000

    # Feature flags
    use_verify: bool = False
    use_calc_tool: bool = False
    use_file_index: bool = False
    use_summaries: bool = False
    runs_dir: Path = field(default_factory=lambda: Path("runs"))
