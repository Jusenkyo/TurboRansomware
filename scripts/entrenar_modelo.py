import json
from app.model import train
print(json.dumps(train(), indent=2, ensure_ascii=False))
