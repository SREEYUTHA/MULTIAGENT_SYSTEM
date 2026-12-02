from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables.

    The settings are intentionally minimal because the calculator API
    does not require a database or complex configuration.  They are
    defined here to keep the rest of the application decoupled from
    hard‑coded values and to make future extensions straightforward.
    """

    app_name: str = "Calculator API"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    # CORS configuration – the frontend will typically run on a
    # different port during development.  Allowing all origins keeps
    # the example simple while still demonstrating how to expose the
    # setting.
    allowed_origins: list[str] = ["*"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

# Instantiate a single global settings object that can be imported
# throughout the application.
settings = Settings()