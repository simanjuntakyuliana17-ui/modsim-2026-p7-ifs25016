import json
import re


def parse_llm_response(result: dict) -> str:
    """
    Ambil field 'response' dari respons LLM, bersihkan markdown code fence,
    lalu parse JSON dan kembalikan string deskripsi produk.
    """
    try:
        content = result.get("response", result)

        # Hapus markdown code fence: ```json ... ``` atau ``` ... ```
        content = re.sub(r"```json\n?|\n?```", "", content).strip()

        parsed = json.loads(content)
        return parsed.get("description", "")
    except Exception as e:
        raise Exception(f"Invalid JSON from LLM: {str(e)}")
