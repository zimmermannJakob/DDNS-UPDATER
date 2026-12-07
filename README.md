# DDNS-UPDATER


A simple app that starts a fastapi webserver listening to DDNS (Dynamic DNS (Domain Name Server)) update requests and calls the Cloudflare API to facilitate the update.
I created this app because my router (FritzBox) can only emit DDNS updates via an URL and not post requests (which the cloudflare API requires).

This project is community driven and not associated with AVM or FritzBox in any way.

## Scope

This is for my private homelab, so only one DNS record is in scope, but extending this app should be simple enough. PRs are welcome, but answerd on a best-effort basis depending on my availability. I will extend it myself, should I need more features. If I am too slow to respond, just fork it. It is free software after all.

## Setup

1. Get `uv`: [https://docs.astral.sh/uv/getting-started/installation/](https://docs.astral.sh/uv/getting-started/installation/)

### Router setup

This varies from router to router.

Configure your router to use DynDNS and hit this application on /ip with `domain`, `username`, `password` and `ipv4`.

For a deployment in your local network and a FritzBox the configured dynDNS update URL might look like this:
```
http://<IP of homeserver>/ip?domain=<domain>&username=<username>&password=<passwd>&ipv4=<ipaddr>
```

### App configuration

Copy the example configuration and augment them with your values.
Find the configuration reference below.

```bash
cp .env.example .env
```
```bash
cp config.example.yaml config.yaml
```

#### Configuration reference

| config key | location | default | description |
|---|---|---|---|
CLOUDFLARE_API_TOKEN | .env | "" | Cloudflare API token with at least `DNS Write` permissions.
log_level | config.yaml | INFO | One of DEBUG, INFO, WARNING, ERROR. Log level of the application. See pythons' logging module.
domain_whitelist | config.yaml | [] | List of domains that the app allows updates for.
auth | config.yaml | [] | List of username, password objects. Used to authenticate requests. See section below for setup instructions.
request_parameters.dns_record_id | config.yaml | "" | Cloudflare DNS record that you want to update.
request_parameters.zone_id | config.yaml | "" | Cloudflare Zone your DNS record resides in.
request_parameters.ttl | config.yaml | 3600 | Time before clients re-fetch IP for DNS entry.
request_parameters.type | config.yaml | A | DNS record type. Only option is `A`, making this config key useless.
request_parameters.proxied | config.yaml | false | Whether to use CloudFlares' proxy service: [https://developers.cloudflare.com/dns/proxy-status/](https://developers.cloudflare.com/dns/proxy-status/)
request_parameters.private_routing | config.yaml | false | Whether to use CloudFlares' private routing service: [https://developers.cloudflare.com/dns/private-origins/private-network-routing/](https://developers.cloudflare.com/dns/private-origins/private-network-routing/)


#### Set username password

In `config.yaml` set auth to:

```
auth:
  - username: <username>
    password_hash: $argon2id$v=...
```

Generate the hash by performing:

```bash
uv run cli.py hash-password
```

### Deployment

#### Docker Compose [recommended]

1. Have a docker compatible container runtime, e.g. docker or podman.

1. Change the port mapping in `docker-compose.yaml` depending on your target, e.g. 80:8080 for deployments on port 80.

1. Start the server:
```bash
docker compose up -d --build
```

To stop the server:
```bash
docker compose down
```

#### Prebuilt container image

Every push to `main` builds the image and pushes it as `latest` and as the commit SHA
(`.github/workflows/build.yaml`). Pull requests only build it.

- GitHub: `ghcr.io/zimmermannjakob/ddns-updater`
- A Forgejo mirror runs the same workflow, because Forgejo reads `.github/workflows`
  when a repository has no `.forgejo/workflows`. The image goes to the instance's registry
  as `<forgejo host>/<owner>/ddns-updater`. This needs a repository secret
  `REGISTRY_TOKEN`: a Forgejo access token with the `write:package` scope. The runner
  must provide a Docker socket to its job containers, and offer the `ubuntu-latest` label.

#### Run the app directly

1. Start the server
```
uv run fastapi run --port 80 --host 0.0.0.0
```

# Copyright notice
DDNS-UPDATER - A simple FastAPI webserver that updates cloudflare DNS entries on request.
Copyright (C) 2026  Jakob Zimmermann

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
