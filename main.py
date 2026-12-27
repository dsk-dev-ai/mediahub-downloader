#!/usr/bin/env python3
"""
MediaHub Downloader - Free, fast, open-source media downloader.

Usage:
    python main.py [url] [options]
    python -m mediahub [url] [options]
"""

import sys


def main():
    from mediahub.cli import main as cli_main

    return cli_main()


if __name__ == "__main__":
    sys.exit(main())
