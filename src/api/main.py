from fastapi import FastAPI
from pydantic import BaseModel
from .hiwork_client import HiworkClient

app = FastAPI(title="Hiwork Checkout API", version="1.0.0")


class LoginRequest(BaseModel):
    email: str | None = None
    password: str | None = None


class GeocodeRequest(BaseModel):
    lat: float
    long: float


def get_client() -> HiworkClient:
    return HiworkClient()


@app.post("/api/login")
async def api_login(body: LoginRequest):
    client = get_client()
    return client.login(email=body.email, password=body.password)


@app.post("/api/checkin")
async def api_checkin():
    client = get_client()
    return client.run_checkin()


@app.post("/api/checkout")
async def api_checkout():
    client = get_client()
    return client.run_checkout()


@app.post("/api/geocode")
async def api_geocode(body: GeocodeRequest):
    client = get_client()
    return client.reverse_geocode(body.lat, body.long)


@app.get("/api/user-info")
async def api_user_info():
    client = get_client()
    return client.fetch_user_info()


@app.get("/health")
async def health():
    return {"status": "ok"}
