"""OBS Studio remote control over obs-websocket v5.

Reads the connection password from the local OBS config, so it keeps working
if the password is rotated in OBS. Nothing is hardcoded.

Usage:
    python obs_control.py status
    python obs_control.py start            # start recording
    python obs_control.py stop             # stop recording, prints the file path
    python obs_control.py pause | resume
    python obs_control.py scenes           # list scenes, marks the active one
    python obs_control.py scene "Scene name"
    python obs_control.py dir              # where recordings are saved
    python obs_control.py raw GetVersion   # any obs-websocket request, for anything not wrapped above
"""

import base64
import hashlib
import json
import os
import sys

import websocket  # websocket-client

CONFIG = os.path.join(
    os.environ["APPDATA"], "obs-studio", "plugin_config", "obs-websocket", "config.json"
)


def load_conn():
    """Port and password, straight from the OBS websocket plugin config."""
    try:
        with open(CONFIG, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except FileNotFoundError:
        die(
            "obs-websocket config not found. In OBS: Tools > WebSocket Server "
            "Settings > Enable WebSocket server."
        )
    if not cfg.get("server_enabled"):
        die("obs-websocket is installed but the server is disabled. Enable it in OBS.")
    return cfg.get("server_port", 4455), cfg.get("server_password", "")


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def auth_string(password, salt, challenge):
    secret = base64.b64encode(hashlib.sha256((password + salt).encode()).digest()).decode()
    return base64.b64encode(hashlib.sha256((secret + challenge).encode()).digest()).decode()


class OBS:
    def __init__(self):
        port, password = load_conn()
        try:
            self.ws = websocket.create_connection(f"ws://127.0.0.1:{port}", timeout=10)
        except (ConnectionRefusedError, OSError) as exc:
            die(f"Could not reach OBS on port {port}. Is OBS running? ({exc})")

        hello = json.loads(self.ws.recv())["d"]
        ident = {"rpcVersion": 1}
        if "authentication" in hello:
            a = hello["authentication"]
            ident["authentication"] = auth_string(password, a["salt"], a["challenge"])
        self.ws.send(json.dumps({"op": 1, "d": ident}))

        reply = json.loads(self.ws.recv())
        if reply.get("op") != 2:
            die(f"OBS refused the connection: {reply}")

    def request(self, request_type, data=None):
        self.ws.send(
            json.dumps(
                {
                    "op": 6,
                    "d": {
                        "requestType": request_type,
                        "requestId": "cc-1",
                        "requestData": data or {},
                    },
                }
            )
        )
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("op") != 7:
                continue  # skip events
            d = msg["d"]
            status = d["requestStatus"]
            if not status["result"]:
                die(f"{request_type} failed: {status.get('comment', status.get('code'))}")
            return d.get("responseData") or {}

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def human_time(ms):
    secs = int(ms or 0) // 1000
    return f"{secs // 60}m {secs % 60}s"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    cmd = sys.argv[1].lower()
    arg = sys.argv[2] if len(sys.argv) > 2 else None
    obs = OBS()

    try:
        if cmd == "status":
            rec = obs.request("GetRecordStatus")
            scene = obs.request("GetCurrentProgramScene")
            where = obs.request("GetRecordDirectory").get("recordDirectory", "?")
            name = scene.get("sceneName") or scene.get("currentProgramSceneName")
            if rec.get("outputActive"):
                state = "PAUSED" if rec.get("outputPaused") else "RECORDING"
                print(f"{state} - {human_time(rec.get('outputDuration'))} elapsed")
            else:
                print("Not recording")
            print(f"Scene:  {name}")
            print(f"Saves to: {where}")

        elif cmd == "start":
            if obs.request("GetRecordStatus").get("outputActive"):
                print("Already recording - ignoring")
            else:
                obs.request("StartRecord")
                print("Recording started")

        elif cmd == "stop":
            if not obs.request("GetRecordStatus").get("outputActive"):
                print("Not recording - nothing to stop")
            else:
                out = obs.request("StopRecord")
                print(f"Recording stopped\nSaved: {out.get('outputPath', '?')}")

        elif cmd == "pause":
            obs.request("PauseRecord")
            print("Recording paused")

        elif cmd == "resume":
            obs.request("ResumeRecord")
            print("Recording resumed")

        elif cmd == "scenes":
            data = obs.request("GetSceneList")
            current = data.get("currentProgramSceneName")
            for sc in reversed(data.get("scenes", [])):
                nm = sc["sceneName"]
                print(f"{'*' if nm == current else ' '} {nm}")

        elif cmd == "scene":
            if not arg:
                die('Give a scene name: obs_control.py scene "My scene"')
            obs.request("SetCurrentProgramScene", {"sceneName": arg})
            print(f"Switched to: {arg}")

        elif cmd == "dir":
            print(obs.request("GetRecordDirectory").get("recordDirectory", "?"))

        elif cmd == "raw":
            if not arg:
                die("Give a request type, e.g. raw GetVersion")
            payload = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
            print(json.dumps(obs.request(arg, payload), indent=2))

        else:
            die(f"Unknown command: {cmd}\n{__doc__}")
    finally:
        obs.close()


if __name__ == "__main__":
    main()
