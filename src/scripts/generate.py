import argparse
import sys
import os

# Add project root to sys.path to allow importing from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.lib.data import DATABASE
from src.lib.utils import fill_explanation

def handle_fill():
    try:
        fill_explanation()
        print("Successfully filled explanations.")
    except Exception as e:
        print(f"Error filling explanations: {e}")
        DATABASE.save()

def main():
    parser = argparse.ArgumentParser(description="Data generation utility")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Fill command
    subparsers.add_parser("fill", help="Fill missing explanations")

    args = parser.parse_args()

    if args.command == "fill":
        handle_fill()

if __name__ == "__main__":
    main()
