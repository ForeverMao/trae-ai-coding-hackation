#!/usr/bin/env python
import os
import sys


def _extract_option(argv, option_name):
    """Extract a custom CLI option and return (value, filtered_argv)."""
    value = None
    filtered = [argv[0]]
    i = 1
    option_prefix = f"{option_name}="
    while i < len(argv):
        arg = argv[i]
        if arg == option_name:
            if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
                raise SystemExit(f"Missing value for {option_name}")
            value = argv[i + 1]
            i += 2
            continue
        if arg.startswith(option_prefix):
            value = arg[len(option_prefix) :]
            if not value:
                raise SystemExit(f"Missing value for {option_name}")
            i += 1
            continue
        filtered.append(arg)
        i += 1
    return value, filtered


def main():
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        pass

    # Custom startup options override values from .env.
    document_id, argv = _extract_option(sys.argv, "--feishu-document-id")
    parent_block_id, argv = _extract_option(argv, "--feishu-parent-block-id")
    if document_id:
        os.environ["FEI_SHU_DOCUMENT_ID"] = document_id
    if parent_block_id:
        os.environ["FEI_SHU_PARENT_BLOCK_ID"] = parent_block_id
    sys.argv = argv

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "notification_assistant.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError("Couldn't import Django. Install dependencies first.") from exc
    # Default to LAN-accessible dev server when no runserver address is provided.
    if len(sys.argv) == 2 and sys.argv[1] == "runserver":
        sys.argv.append("0.0.0.0:6767")
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
