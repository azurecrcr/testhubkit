"""JSON / Base64 / URL / ??? / ?? Diff ????? API?"""

from __future__ import annotations

from flask import Blueprint

from . import base64_converter, json_formatter, text_diff, timestamp_converter, url_converter


def register_routes(bp: Blueprint) -> None:
    json_formatter.register_routes(bp)
    base64_converter.register_routes(bp)
    url_converter.register_routes(bp)
    timestamp_converter.register_routes(bp)
    text_diff.register_routes(bp)
