#!/usr/bin/env python3
"""PoC académica local: jamás ingresar información personal real."""
import os
import sys

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orienta_poc.settings")
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    execute_from_command_line(sys.argv)
