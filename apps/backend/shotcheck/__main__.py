import uvicorn

from shotcheck.core.config import Settings
from shotcheck.main import create_app


def main() -> None:
    settings = Settings()
    uvicorn.run(create_app(settings), host="127.0.0.1", port=settings.port)


if __name__ == "__main__":
    main()
