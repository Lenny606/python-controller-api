# server.py
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
import subprocess
import platform
from ctypes import POINTER, cast
from typing import Annotated

# For Windows pycaw
try:
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
except ImportError:
    pass

API_TOKEN = "4aMxQgXAkGWcOXwoppr"

app = FastAPI(title="Laptop Control API", version="1.0")


# ---------- Security dependency ----------
def verify_token(request: Request):
    token = request.headers.get("X-API-TOKEN")
    if token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")


# ---------- Volume control ----------
def set_volume_percent(percent: int):
    percent = max(0, min(100, int(percent)))
    system = platform.system()

    if system == "Windows":
        try:
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(percent / 100.0, None)
            return True, "ok"
        except Exception as e:
            return False, str(e)

    elif system == "Linux":
        try:
            subprocess.check_call(["amixer", "sset", "Master", f"{percent}%"])
            return True, "ok"
        except Exception:
            try:
                subprocess.check_call(
                    ["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{percent}%"]
                )
                return True, "ok"
            except Exception as e:
                return False, str(e)

    return False, f"Unsupported OS: {system}"


# ---------- API endpoints ----------
@app.post("/volume")
async def set_volume(
    body: dict, _: Annotated[None, Depends(verify_token)]
):
    if "level" not in body:
        raise HTTPException(status_code=400, detail="Provide JSON {level: 0-100}")

    ok, msg = set_volume_percent(body["level"])
    if ok:
        return {"status": "ok", "level": int(body["level"])}
    return JSONResponse(status_code=500, content={"status": "error", "message": msg})


@app.get("/ping")
async def ping(_: Annotated[None, Depends(verify_token)]):
    return {"status": "alive"}


# ---------- Run ----------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=5000, reload=True)
