import os
import requests
from flask_consulate import Consul as FlaskConsul


# configuration helpers
def get_consul_url() -> str:
    host = os.getenv("CONSUL_HOST", "consul")
    port = os.getenv("CONSUL_PORT", "8500")
    return f"http://{host}:{port}"


def register_service(app, *, name: str, port: int, tags=None, interval="10s", address: str | None = None) -> None:
    """Register a Flask application with Consul using flask-consulate.

    :param app: the Flask application object
    :param name: logical service name used in Consul
    :param port: port on which the service is listening
    :param tags: optional list of tags
    :param interval: health check interval string
    :param address: explicit address (defaults to SERVICE_ADDRESS env var)
    """
    consul = FlaskConsul(app=app)
    service_addr = address or os.getenv("SERVICE_ADDRESS", name)
    consul.register_service(
        name=name,
        port=port,
        address=service_addr,
        tags=tags or [],
        interval=interval,
        httpcheck=f"http://{service_addr}:{port}/healthcheck",
    )


def discover_service_url(service_name: str) -> str:
    """Query Consul's HTTP API and return a base URL for an available node.

    Raises RuntimeError if no healthy instance is found or the request fails.
    """
    url = f"{get_consul_url()}/v1/health/service/{service_name}?passing=true"
    try:
        r = requests.get(url, timeout=3)
        r.raise_for_status()
        nodes = r.json()
    except Exception as exc:
        raise RuntimeError(f"could not contact consul ({exc})")
    
    if not nodes:
        raise RuntimeError(f"servicio {service_name} no disponible en Consul")
    
    svc = nodes[0]["Service"]
    addr = svc.get("Address") or nodes[0]["Node"].get("Address")
    port = svc.get("Port")
    return f"http://{addr}:{port}"
