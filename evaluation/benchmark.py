#!/usr/bin/env python3
"""Command-line entry point for the language-identification benchmark."""


def main() -> None:
    from language_detector.benchmark import main as run_benchmark

    run_benchmark()


if __name__ == "__main__":
    main()
