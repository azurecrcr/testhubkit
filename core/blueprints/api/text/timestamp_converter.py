from __future__ import annotations

from flask import Blueprint, jsonify, request

from core.services.text.dev_assistant_codecs import convert_timestamp_codec


def register_routes(bp: Blueprint) -> None:
    @bp.route("/timestamp-converter", methods=["POST"])
    def timestamp_converter():
        data = request.json or {}
        action = data.get("action", "to_datetime")
        value = data.get("value", "")
        unit = data.get("unit", "auto")
        try:
            result = convert_timestamp_codec(action, value, unit=unit)
            return jsonify({"result": result, "error": None})
        except Exception as exc:
            return jsonify({"result": None, "error": str(exc)})
