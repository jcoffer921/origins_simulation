"""One conversation, version B: the player types freely, and a small model on this computer puts the replies into words.
Marked EXAMPLE, outside the game and the engine. It talks to 127.0.0.1 only, and nothing is sent anywhere.

Usage: py -3.14 tools/talk_model.py

What Python decides is in talk_rules.py. The model and the program that runs it lie outside the repository, in the folder
origin-local-model of the user (or ORIGIN_MODEL_DIR). Nothing here downloads anything.
"""
import contextlib
import json
import os
import pathlib
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

import talk_rules as rules
import talk_written
from talk import person

FOLDER = pathlib.Path(os.environ.get("ORIGIN_MODEL_DIR") or pathlib.Path.home() / "origin-local-model")
ROOM = 8192  # tokens for the brief and the whole conversation


class NoModel(Exception):
    pass


class Model:
    """A running model. `kind` names the kind of move, `reply` writes what the person says. Both are checked by whoever calls them."""

    def __init__(self, port: int, warmth: float = 0.7):
        self.port, self.warmth, self.seed = port, warmth, 1

    def _ask(self, messages: list[dict], **more) -> str:
        body = {"messages": messages, "top_p": 0.95, "top_k": 64, "seed": self.seed, "max_tokens": 160, "cache_prompt": True, **more}
        self.seed += 1
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never through a proxy
        with opener.open(request, timeout=120) as answer:
            return json.load(answer)["choices"][0]["message"].get("content") or ""

    def kind(self, messages: list[dict]) -> str | None:
        text = self._ask(messages, temperature=0, response_format={"type": "json_schema", "json_schema": {"name": "kind", "strict": True, "schema": rules.schema()}})
        try:
            return json.loads(text)["kind"]
        except (ValueError, KeyError, TypeError):
            return None

    def reply(self, messages: list[dict]) -> str:
        return self._ask(messages, temperature=self.warmth).strip().strip('"').strip()


@contextlib.contextmanager
def running():
    """Start the model for as long as it is needed."""
    servers, models = sorted(FOLDER.rglob("llama-server.exe")), [path for path in sorted(FOLDER.rglob("*.gguf")) if "mmproj" not in path.name]
    if not servers or not models:
        raise NoModel(f"There is no model in {FOLDER} yet.")
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    command = [str(servers[0]), "-m", str(models[0]), "--host", "127.0.0.1", "--port", str(port), "-c", str(ROOM), "-ngl", "99", "--parallel", "1", "--jinja", "--offline", "--no-ui", "--reasoning", "off", "--reasoning-budget", "0"]
    with (FOLDER / "last-run.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            until = time.monotonic() + 180
            while True:
                if process.poll() is not None or time.monotonic() > until:
                    raise NoModel(f"The model did not start. The reason is in {FOLDER / 'last-run.log'}.")
                try:
                    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{port}/health", timeout=2) as health:
                        if health.status == 200:
                            break
                except (urllib.error.URLError, OSError):
                    time.sleep(0.3)
            model = Model(port)
            model.process = process
            yield model
        finally:
            process.terminate()
            process.wait(20)


def answer(talk: rules.Talk, text: str, model) -> dict:
    """One exchange: the kind, what it changes, and at most two tries at a reply, then a written line. Returns what happened, for the check."""
    started, kind = time.perf_counter(), model.kind(rules.kind_messages(talk, text))
    rules.understood(talk, kind if kind in rules.KINDS else "be there")
    tries, asked = [], rules.messages(talk, text)
    held, telling = "secret" not in talk.out, talk.telling()
    for _ in range(2):
        reply = model.reply(asked)
        tries.append({"reply": reply, "wrong": rules.broken(talk, text, reply)})
        if not tries[-1]["wrong"]:
            break
    plain = bool(set(tries[-1]["wrong"]) - {"half told"})  # half of it is no fault, and it comes up again
    if plain:
        reply = rules.plain(talk, text, kind)
    rules.wrote(talk, text, reply)
    return {"text": text, "kind": kind, "reply": reply, "plain": plain, "tries": tries, "held": held, "telling": telling, "knew": sorted(talk.out), "opened": talk.opened,
            "seconds": time.perf_counter() - started}


def play(model, read=input) -> list[str]:
    talk, shown = rules.Talk(person.MAIN, person), []

    def show(text: str) -> None:
        shown.append(text)
        print(f"\n{text}\n")

    print("EXAMPLE, version B. A test outside the game. Say or do whatever you like, in your own words.")
    for meeting, scene in enumerate((person.FIRST, person.AGAIN), 1):
        if meeting == 2:
            rules.two_weeks(talk)
        show(scene)
        talk.said.append((meeting, "person", scene.split("\n\n")[-1]))
        for _ in range(rules.EXCHANGES):
            while not (text := read("> ").strip()):
                print("Type something. To say nothing, type what you do instead.")
            shown.append("You: " + text)
            found = answer(talk, text[:600], model)
            show(found["reply"] if found["plain"] else f"\"{found['reply']}\"")
        show(person.ENDS["first" if meeting == 1 else rules.ending(talk)])
    return shown


def main() -> None:
    print("Starting the model on this computer. This takes a moment.")
    with running() as model:
        shown = play(model)
    talk_written.ask_four("B", shown)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except NoModel as why:
        print(why)
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Nothing was kept.")
