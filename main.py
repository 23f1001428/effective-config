from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os

load_dotenv()

app = FastAPI()

# Allow browser requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Defaults
# -----------------------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

# -----------------------
# YAML
# -----------------------
with open("config.development.yaml") as f:
    config.update(yaml.safe_load(f))

# -----------------------
# .env
# -----------------------
if os.getenv("APP_PORT"):
    config["port"] = int(os.getenv("APP_PORT"))

if os.getenv("NUM_WORKERS"):
    config["workers"] = int(os.getenv("NUM_WORKERS"))

# -----------------------
# OS ENV
# -----------------------
for k, v in os.environ.items():

    if not k.startswith("APP_"):
        continue

    key = k[4:].lower()

    if key == "port":
        config["port"] = int(v)

    elif key == "workers":
        config["workers"] = int(v)

    elif key == "debug":
        config["debug"] = v.lower() in (
            "true",
            "1",
            "yes",
            "on",
        )

    else:
        config[key] = v


def convert(key, value):

    if key in ("port", "workers"):
        return int(value)

    if key == "debug":
        return value.lower() in (
            "true",
            "1",
            "yes",
            "on",
        )

    return value


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):

    result = config.copy()

    for item in set:
        if "=" in item:
            k, v = item.split("=", 1)
            result[k] = convert(k, v)

    result["api_key"] = "****"

    return result