#!/usr/bin/env python
"""Django command-line utility for the Foodie Calorie Counter project."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'foodie.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Make sure it is installed and that you "
            "have activated the correct virtual environment before running "
            "this script."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
