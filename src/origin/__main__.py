"""The headless runner: python -m origin [--saves DIR] new|advance|resume|cancel|status NAME
or: python -m origin [--saves DIR] upgrade OLD NEW"""
import argparse
import pathlib
import secrets

from origin.engine import versions
from origin.engine.commands import CommandError, Saves
from origin.knowledge import player


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="origin", description="Run a world without a browser.")
    parser.add_argument("--saves", type=pathlib.Path, default=pathlib.Path("saves"))
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="generate the three-settlement test region")
    new.add_argument("name")
    new.add_argument("--seed", type=int, default=1)
    advance = commands.add_parser("advance", help="move a world forward")
    advance.add_argument("name")
    advance.add_argument("--months", type=int, required=True)
    commands.add_parser("status", help="date and player-visible counts").add_argument("name")
    commands.add_parser("resume", help="finish an interrupted advance").add_argument("name")
    commands.add_parser("cancel", help="give up the rest of an interrupted advance and keep "
                                       "the date reached").add_argument("name")
    older = commands.add_parser("upgrade", help="write a current copy of an older save")
    older.add_argument("old")
    older.add_argument("name")
    args = parser.parse_args(argv)
    try:
        print(versions.start())
        saves = Saves(args.saves)
        if args.command == "new":
            saves.new_world(args.name, seed=args.seed)
        elif args.command == "advance":
            saves.advance(args.name, secrets.token_hex(16),
                          saves.status(args.name)["revision"], months=args.months)
        elif args.command in ("resume", "cancel"):
            act = saves.resume if args.command == "resume" else saves.cancel_remaining
            act(args.name, secrets.token_hex(16), saves.status(args.name)["revision"])
        elif args.command == "upgrade":
            saves.upgrade(args.old, args.name)
        _report(saves, args.name)
    except (CommandError, versions.EngineError) as error:
        parser.exit(1, f"{error}\n")


def _report(saves: Saves, name: str) -> None:
    status = saves.status(name)
    unfinished = status["unfinished"]
    conn = player.open_read(saves.path(name))
    try:
        data = player.PlayerView(conn).overview()
    finally:
        conn.close()
    print(f"{name}: {data['date']}, living {data['living']}, births {data['births']},"
          f" deaths {data['deaths']}")
    print(", ".join(f"{s['name']} {s['living']}" for s in data["settlements"]))
    if status["running"]:
        print("A run is in progress in another window or program.")
    elif unfinished:
        print(f"An advance to {unfinished['to']} was interrupted at {unfinished['reached']}. "
              "Use resume to finish it or cancel to stay at this date.")


if __name__ == "__main__":
    main()
