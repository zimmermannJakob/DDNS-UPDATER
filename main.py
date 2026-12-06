import logging
import os
from ipaddress import IPv4Address
from pathlib import Path

import argon2
import yaml
from cloudflare import Cloudflare, PermissionDeniedError
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from pydantic_extra_types.domain import DomainStr

from model import ConfigFile

config_file = "./config.yaml" if Path("./config.yaml").exists() else "/app/config.yaml"

with open(config_file, "r") as file:
    config = ConfigFile(**yaml.safe_load(file.read()))

log_level_map = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
}

log_level = log_level_map.get(config.log_level, logging.WARNING)

logging.basicConfig(level=log_level)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI()
client = Cloudflare(api_token=os.getenv("CLOUDFLARE_API_TOKEN"))
ph = argon2.PasswordHasher()


@app.get("/ip", status_code=status.HTTP_200_OK)
async def ip(domain: DomainStr, username: str, password: str, ipv4: IPv4Address):
    authenticated = False
    for auth in config.auth:
        if auth.username == username:
            try:
                if ph.verify(hash=auth.password_hash, password=password):
                    authenticated = True
                    break
            except argon2.exceptions.InvalidHashError:
                logger.warning(
                    "The configured password hash can not be parsed. Make sure to generate it using 'cli.py'."
                )
                authenticated = False
                break
            except argon2.exceptions.VerificationError:
                authenticated = False
                break

    if not authenticated:
        logger.warning(
            f"Unauthenticated user {username} tried to change domain {domain} to {ipv4} (IPV4)"
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password.")

    if domain not in config.domain_whitelist:
        logger.warning(
            f"Authenticated user {username} tried to change non whitelisted domain {domain} to {ipv4} (IPV4)"
        )
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "No update allowed for provided domain."
        )

    logger.info(f"Changing domain {domain} to {ipv4} (IPV4)")

    try:
        record_response = client.dns.records.update(
            name=domain, content=str(ipv4), **config.request_parameters.model_dump()
        )
    except PermissionDeniedError:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Cloudflare API token carries insufficient permissions.",
        )

    logger.info(record_response)
