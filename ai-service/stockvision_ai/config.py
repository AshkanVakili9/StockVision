from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Read from the environment (AI_ prefix), or from the .env in the repo root."""

    model_config = SettingsConfigDict(
        env_prefix="AI_", env_file=ROOT.parent / ".env", extra="ignore"
    )

    backend_url: str
    service_key: str
    camera_id: int
    source: str
    weights: str
    classes: list[str]
    line: tuple[float, float, float, float]
    confidence: float = 0.5
    # Swap which side of the line counts as "inside the warehouse"
    reverse_direction: bool = False
