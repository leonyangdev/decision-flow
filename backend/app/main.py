from app.core.config import settings

print(settings.model_dump_json(indent=2))
