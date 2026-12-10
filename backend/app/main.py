"""Phase 4.2 — serveur de laboratoire ESP32 ↔ FastAPI.

Aucune authentification, persistance, action physique ou donnée réelle.
Ne PAS exposer ce serveur au-delà d'un réseau local de confiance.
La route _lab/echo est volontairement hors contrat OpenAPI de phase 2.
"""

from datetime import datetime, timezone

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(
    title="Alarme IoT — laboratoire réseau 4.2",
    version="0.2.0-lab",
    description="Test temporaire du transport HTTP+JSON, sans sécurité applicative.",
)


class EchoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    device_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,32}$")
    sequence: int = Field(ge=0, le=2_147_483_647)
    message: str = Field(min_length=1, max_length=64)


class EchoResponse(BaseModel):
    ack: bool
    device_id: str
    sequence: int
    received_message: str
    server_time_utc: str


@app.get("/health", tags=["Laboratoire"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "alarme-iot-lab"}


@app.post("/api/v1/_lab/echo", response_model=EchoResponse, tags=["Laboratoire"])
def echo(payload: EchoRequest) -> EchoResponse:
    # Pas de stockage, pas de commande et aucun log du corps reçu.
    return EchoResponse(
        ack=True,
        device_id=payload.device_id,
        sequence=payload.sequence,
        received_message=payload.message,
        server_time_utc=datetime.now(timezone.utc).isoformat(),
    )
