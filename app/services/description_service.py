from app.extensions import SessionLocal
from app.models.product_request import ProductRequest
from app.models.description import Description
from app.services.llm_service import generate_from_llm
from app.utils.parser import parse_llm_response


def create_description(product_name: str, features: list, platform: str, tone: str) -> dict:
    """
    1. Simpan ProductRequest ke database.
    2. Buat prompt dan panggil LLM.
    3. Parse respons dan simpan Description.
    4. Kembalikan data hasil.
    """
    session = SessionLocal()
    try:
        # Simpan request
        features_str = ", ".join(features) if isinstance(features, list) else features
        product_req = ProductRequest(
            product_name=product_name,
            features=features_str,
            platform=platform,
            tone=tone,
        )
        session.add(product_req)
        session.commit()
        session.refresh(product_req)

        # Buat prompt untuk LLM
        tone_label = {
            "formal": "formal dan profesional",
            "santai": "santai dan ramah",
            "persuasif": "persuasif dan menarik",
        }.get(tone, tone)

        prompt = (
            f"Buatkan deskripsi produk e-commerce yang {tone_label} untuk platform {platform}.\n"
            f"Nama produk: {product_name}\n"
            f"Fitur utama: {features_str}\n\n"
            f"Kembalikan HANYA dalam format JSON berikut, tanpa teks lain:\n"
            f'{{"description": "<isi deskripsi produk di sini>"}}'
        )

        llm_result = generate_from_llm(prompt)
        description_text = parse_llm_response(llm_result)

        # Simpan Description
        desc = Description(content=description_text, request_id=product_req.id)
        session.add(desc)
        session.commit()
        session.refresh(desc)

        return {
            "id": desc.id,
            "product_name": product_name,
            "features": features,
            "platform": platform,
            "tone": tone,
            "description": description_text,
            "created_at": desc.created_at.isoformat(),
        }
    finally:
        session.close()


def get_all_descriptions(page: int = 1, per_page: int = 100) -> dict:
    """Ambil semua deskripsi dengan paginasi."""
    session = SessionLocal()
    try:
        query = (
            session.query(Description, ProductRequest)
            .join(ProductRequest, Description.request_id == ProductRequest.id)
        )
        total = query.count()
        rows = (
            query.order_by(Description.id.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )

        data = [
            {
                "id": desc.id,
                "product_name": req.product_name,
                "features": req.features,
                "platform": req.platform,
                "tone": req.tone,
                "description": desc.content,
                "created_at": desc.created_at.isoformat(),
            }
            for desc, req in rows
        ]

        return {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page,
            "data": data,
        }
    finally:
        session.close()


def delete_description(description_id: int) -> bool:
    """Hapus satu deskripsi berdasarkan ID. Kembalikan True jika berhasil."""
    session = SessionLocal()
    try:
        desc = session.query(Description).filter(Description.id == description_id).first()
        if not desc:
            return False
        session.delete(desc)
        session.commit()
        return True
    finally:
        session.close()
