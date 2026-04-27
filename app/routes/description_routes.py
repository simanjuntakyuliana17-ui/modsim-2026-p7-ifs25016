from flask import Blueprint, request, jsonify
from app.services.description_service import (
    create_description,
    get_all_descriptions,
    delete_description,
)

description_bp = Blueprint("description", __name__)


@description_bp.route("/descriptions/generate", methods=["POST"])
def generate():
    data = request.get_json()

    product_name = data.get("product_name", "").strip()
    features = data.get("features", [])
    platform = data.get("platform", "").strip()
    tone = data.get("tone", "").strip()

    if not product_name:
        return jsonify({"error": "product_name wajib diisi"}), 400
    if not features:
        return jsonify({"error": "features wajib diisi (minimal 1 fitur)"}), 400
    if not platform:
        return jsonify({"error": "platform wajib diisi"}), 400
    if not tone:
        return jsonify({"error": "tone wajib diisi"}), 400

    # features bisa berupa list atau string koma-separated
    if isinstance(features, str):
        features = [f.strip() for f in features.split(",") if f.strip()]

    try:
        result = create_description(product_name, features, platform, tone)
        return jsonify(result), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@description_bp.route("/descriptions", methods=["GET"])
def get_all():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    data = get_all_descriptions(page=page, per_page=per_page)
    return jsonify(data), 200


@description_bp.route("/descriptions/<int:description_id>", methods=["DELETE"])
def delete(description_id):
    success = delete_description(description_id)
    if not success:
        return jsonify({"error": f"Deskripsi dengan ID {description_id} tidak ditemukan"}), 404
    return jsonify({"message": f"Deskripsi ID {description_id} berhasil dihapus"}), 200
