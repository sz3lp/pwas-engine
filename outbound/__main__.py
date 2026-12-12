"""
Executable entrypoint for PWAS Outbound Dispatch Engine.
Allows direct execution via `python -m outbound`.
"""

from .cli import main

if __name__ == "__main__":
    main()
