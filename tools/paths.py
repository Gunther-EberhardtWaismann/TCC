import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICES = ("gateway", "identity", "activity", "assistant", "portal", "production", "planning")


def folders(root=ROOT):
    return [os.path.join(root, "shared")] + [os.path.join(root, "services", name) for name in SERVICES]


def install(root=ROOT):
    for folder in folders(root):
        if folder not in sys.path:
            sys.path.insert(0, folder)
