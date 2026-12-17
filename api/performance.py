import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.http_utils import JsonHandler  # noqa: E402


class handler(JsonHandler):
    route = "performance"
