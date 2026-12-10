from __future__ import annotations

from flask import Blueprint, jsonify, request

from core.services.text.dev_assistant_codecs import compute_text_char_diff


def register_routes(bp: Blueprint) -> None:
    @bp.route("/text-diff", methods=["POST"])
    def text_diff():
        data = request.json or {}
        left = data.get("left", "")
        right = data.get("right", "")
        ignore_whitespace = bool(data.get("ignore_whitespace", False))
        try:
            result = compute_text_char_diff(left, right, ignore_whitespace=ignore_whitespace)
            return jsonify({"result": result, "error": None})
        except Exception as exc:
            return jsonify({"result": None, "error": str(exc)})
