"""python -m origin.web [--saves DIR] [--port N] [--developer]"""
import argparse
import pathlib

from origin.engine import versions
from origin.web.server import make_server


def main() -> None:
    parser = argparse.ArgumentParser(prog="origin.web")
    parser.add_argument("--saves", type=pathlib.Path, default=pathlib.Path("saves"))
    parser.add_argument("--port", type=int, default=8026)
    parser.add_argument("--developer", action="store_true",
                        help="also serve pages that show engine truth")
    args = parser.parse_args()
    try:
        print(versions.start())
    except versions.EngineError as error:
        parser.exit(1, f"{error}\n")
    try:
        server = make_server(args.saves, port=args.port, developer=args.developer)
    except OSError:
        parser.exit(1, f"Port {args.port} is not available. Stop the other server or "
                       "choose another with --port.\n")
    print(f"Open http://127.0.0.1:{server.server_address[1]}/  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
