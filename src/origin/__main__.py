"""The headless runner: python -m origin [--saves DIR] new|advance|status NAME"""
import argparse
import pathlib
import secrets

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
    args = parser.parse_args(argv)
    saves = Saves(args.saves)
    try:
        if args.command == "new":
            saves.new_world(args.name, seed=args.seed)
        elif args.command == "advance":
            saves.advance(args.name, secrets.token_hex(16),
                          saves.status(args.name)["revision"], months=args.months)
        _report(saves, args.name)
    except CommandError as error:
        parser.exit(1, f"{error}\n")


def _report(saves: Saves, name: str) -> None:
    unfinished = saves.status(name)["unfinished"]
    conn = player.open_read(saves.path(name))
    try:
        data = player.PlayerView(conn).overview()
    finally:
        conn.close()
    print(f"{name}: {data['date']}, living {data['living']}, births {data['births']},"
          f" deaths {data['deaths']}")
    print(", ".join(f"{s['name']} {s['living']}" for s in data["settlements"]))
    if unfinished:
        print(f"An interrupted run has not finished; advancing completes it up to {unfinished}.")


if __name__ == "__main__":
    main()
