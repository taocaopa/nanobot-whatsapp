"""CLI for NanoBot WhatsApp"""

import subprocess
import sys


def main():
    """Main entry point - delegates to nanobot CLI"""
    # Pass through to nanobot
    subprocess.run(["nanobot"] + sys.argv[1:])


if __name__ == "__main__":
    main()
