import logging
import os
import sys
from typing import Annotated

import typer
from argon2 import PasswordHasher
from cloudflare import Cloudflare
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

app = typer.Typer()


@app.command()
def hash_password(
    password: Annotated[
        str, typer.Option(prompt=True, confirmation_prompt=True, hide_input=True)
    ],
):
    ph = PasswordHasher()
    print(ph.hash(password))


@app.command()
def list_dns_records(zone_id: str):
    load_dotenv()
    token = os.getenv("CLOUDFLARE_API_TOKEN", "")

    if token == "":
        logger.error(
            "No Cloudflare API token specified. Set it in .env file or via export CLOUDFLARE_API_TOKEN=''"
        )
        sys.exit(1)

    client = Cloudflare(api_token=token)

    # TODO: pagination
    page = client.dns.records.list(zone_id=zone_id, type="A")

    for entry in page:
        print(entry.id, entry.name, entry.content)


if __name__ == "__main__":
    app()
