from __future__ import annotations

from flask import Blueprint, jsonify, request

from core.services.text.dev_assistant_codecs import convert_url_codec


def register_routes(bp: Blueprint) -> None:
    @bp.route("/url-converter", methods=["POST"])
    def url_converter():
        data = request.json or {}
        action = data.get("action", "encode")
        text = data.get("text", "")
        plus = bool(data.get("plus", False))
        try:
            result = convert_url_codec(action, text, plus=plus)
            return jsonify({"result": result, "error": None})
        except Exception as exc:
            return jsonify({"result": None, "error": str(exc)})
