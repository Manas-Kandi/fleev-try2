from .db import ensure_schemas, engine
from .models import Base


def main():
    ensure_schemas()
    Base.metadata.create_all(bind=engine)
    print("DB initialized.")


if __name__ == "__main__":
    main()

