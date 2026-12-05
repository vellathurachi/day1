import argparse

from atlas_copilot import __version__


def main() -> None:
    parser = argparse.ArgumentParser(prog="atlas", description="Atlas Copilot CLI")
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.parse_args()


if __name__ == "__main__":
    main()
