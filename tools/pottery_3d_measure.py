"""Frame rate and screenshots of the 3D trial (tools/pottery_3d.py).

Usage: py -3.14 tools/pottery_3d_measure.py OUT_DIR [LEFT TOP]

Opens Edge or Chrome over a whole screen for about a minute: do not touch the mouse or the keyboard. LEFT and TOP
are a point on the screen to use, which should have 1920 x 1080. Maya walks through all three rooms while the camera
turns, in both looks and at all three distances: first as it is played, then without waiting for the screen, which
shows what is left in reserve. Pictures and result.json go to OUT_DIR. Nothing leaves this machine.
"""
import base64
import contextlib
import ctypes
import importlib.util
import json
import pathlib
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SECONDS = 4
LOOKS, DISTANCES = ("pixel", "clean"), ("close", "standard", "far")
# On the way through all rooms, always turning. The real page draws; this only steers.
STEER = """(look, zoom) => { trial.place(0, 2.5); trial.look = look; trial.eye.set(zoom, 0, 35 + zoom * 12.5); trial.frames = null; clearInterval(window.steer); let n = 0;
  const spots = [[-3, 1.4], [-6.5, 1], [0, -2.4], [6, 1], [5.6, -1.8], [0, 1.6]]; window.steer = setInterval(() => { if (!trial.path.length) trial.go(...spots[n++ % 6]); trial.eye.turn(0.02); }, 16); }"""


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


def on_mains() -> bool:
    state = (ctypes.c_ubyte * 12)()
    ctypes.windll.kernel32.GetSystemPowerStatus(state)
    return state[0] == 1


@contextlib.contextmanager
def window(tool, program, address, corner, *more):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        profile = pathlib.Path(folder) / "profile"
        process = subprocess.Popen([program, "--remote-debugging-port=0", f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
                                    "--disable-background-networking", f"--window-position={corner[0]},{corner[1]}", "--force-device-scale-factor=1", "--kiosk", *more, address],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tools = None
        try:
            marker, end = profile / "DevToolsActivePort", time.monotonic() + 30
            while not (marker.exists() and marker.read_text().strip()) and time.monotonic() < end:
                time.sleep(0.1)
            with urllib.request.urlopen(f"http://127.0.0.1:{marker.read_text().split()[0]}/json/list") as reply:
                target = next(t for t in json.load(reply) if t["type"] == "page" and t["url"].startswith(address))
            tools = tool.DevTools(target["webSocketDebuggerUrl"])
            yield tools
        finally:
            if tools:
                with contextlib.suppress(RuntimeError, OSError):
                    tools.call("Browser.close")
                tools.sock.close()
            with contextlib.suppress(subprocess.TimeoutExpired):
                process.wait(timeout=15)
            if process.poll() is None:
                process.kill()


def figures(frames):
    past = sorted(one for one, _ in frames)
    slow = past[-max(1, len(past) // 100):]
    return {"frames": len(past), "typical fps": round(1000 / statistics.median(past), 1), "average fps": round(1000 / statistics.fmean(past), 1),
            "slowest 1 in 100, fps": round(1000 / statistics.fmean(slow), 1), "worst single frame, ms": round(past[-1], 1),
            "script a frame, ms": round(statistics.median(took for _, took in frames), 2)}


def main(out, corner):
    out.mkdir(parents=True, exist_ok=True)
    acceptance, trial = module("browser_acceptance"), module("pottery_3d")
    program = next(p for p in acceptance.BROWSERS if pathlib.Path(p).exists())
    serving = trial.server(0)
    threading.Thread(target=serving.serve_forever, daemon=True).start()
    address, result = f"http://127.0.0.1:{serving.server_address[1]}/", {"mains power": on_mains(), "browser": pathlib.Path(program).stem}
    for run, more in (("as played", ()), ("without waiting for the screen", ("--disable-gpu-vsync", "--disable-frame-rate-limit"))):
        with window(acceptance, program, address, corner, *more) as tools:
            def js(what, wait=False):
                reply = tools.call("Runtime.evaluate", expression=what, returnByValue=True, awaitPromise=wait)
                if "exceptionDetails" in reply:
                    raise RuntimeError(what)
                return reply["result"].get("value")
            while not js("Boolean(window.trial && trial.ready)"):
                time.sleep(0.1)
            time.sleep(1.5)
            result["size"] = js("[trial.renderer.domElement.width, trial.renderer.domElement.height, screen.width, screen.height]")
            result["graphics"] = js("(() => { const g = trial.renderer.getContext(); return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL); })()")
            for look in LOOKS:
                for zoom, distance in enumerate(DISTANCES):
                    js(f"({STEER})('{look}', {zoom})")
                    time.sleep(0.5)
                    js("trial.frames = []; 0")
                    time.sleep(SECONDS)
                    seen = figures(js("trial.frames"))
                    if more:  # drawn in bursts, so only the average means anything
                        seen = {name: seen[name] for name in ("frames", "average fps")}
                    result.setdefault(run, {})[f"{look}, {distance}"] = seen
                    print(run, "|", look, distance, seen, flush=True)
            if not more:
                for look in LOOKS:
                    for zoom, distance in enumerate(DISTANCES):
                        js(f"clearInterval(steer); trial.paused = true; trial.place(0, 1.6); trial.look = '{look}'; trial.eye.set({zoom}, 0, {35 + zoom * 12.5}); trial.settle(); trial.draw()")
                        time.sleep(0.2)
                        js("trial.draw()")
                        (out / f"{look}-{zoom + 1}-{distance}.png").write_bytes(base64.b64decode(tools.call("Page.captureScreenshot")["data"]))
    serving.shutdown()
    print(result["size"], result["graphics"], "mains power:", result["mains power"])
    (out / "result.json").write_text(json.dumps(result, indent=1), "utf-8")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4):
        raise SystemExit(__doc__)
    main(pathlib.Path(sys.argv[1]), sys.argv[2:4] or ("0", "0"))
