import re

def parse_natural_instruction(text: str):
    text_lower = text.lower().strip()

    # 1. Delete intent
    if any(kw in text_lower for kw in ["hapus", "delete", "remove"]):
        return parse_delete_instruction(text_lower)

    # 2. Status / Laundry intent
    elif any(kw in text_lower for kw in ["cuci", "laundry", "kotor", "bersih"]):
        return parse_status_instruction(text_lower)

    # 3. Add item intent
    # e.g. "tambah kaos putih kasual kategori atasan" or "tambahkan kemeja hitam formal di atasan"
    elif text_lower.startswith("tambah") or text_lower.startswith("add"):
        return parse_add_instruction(text_lower)

    # 4. Recommendation intent
    # e.g. "rekomendasi outfit formal", "mau pakai apa buat kasual", "carikan baju untuk interview"
    elif any(kw in text_lower for kw in ["rekomendasi", "rekomendasikan", "carikan", "mau pakai apa", "outfit buat", "pakai apa"]):
        return parse_recommend_instruction(text_lower)

    # 5. Schedule intent
    # e.g. "jadwalkan outfit besok", "lihat jadwal", "jadwal pakaian"
    elif any(kw in text_lower for kw in ["jadwal", "jadwalkan"]):
        return parse_schedule_instruction(text_lower)

    # 6. List items intent
    # e.g. "lihat baju", "daftar pakaian", "list wardrobe", "tampilkan lemari"
    elif any(kw in text_lower for kw in ["lihat", "daftar", "list", "tampilkan", "lemari"]):
        return {"intent": "list", "raw": text}

    # Default fallback / unknown
    return {"intent": "unknown", "raw": text}

def parse_add_instruction(text: str):
    # Remove leading command word
    clean_text = re.sub(r'^(tambah(kan)?|add)\s+', '', text)

    # Categories
    categories = ["atasan", "bawahan", "outer", "sepatu", "aksesoris"]
    found_category = "atasan" # default
    for cat in categories:
        if cat in clean_text:
            found_category = cat
            clean_text = clean_text.replace(cat, "")
            break

    # Styles
    styles = ["kasual", "formal", "streetwear", "vintage", "sporty"]
    found_style = "kasual" # default
    for sty in styles:
        if sty in clean_text:
            found_style = sty
            clean_text = clean_text.replace(sty, "")
            break

    # Colors
    colors = ["hitam", "putih", "navy", "abu-abu", "abu", "coklat", "merah", "biru", "hijau", "kuning", "pink"]
    found_color = "hitam" # default
    for col in colors:
        if col in clean_text:
            found_color = col
            clean_text = clean_text.replace(col, "")
            break

    # Clean unused keywords
    clean_text = re.sub(r'\b(kategori|kategori:)\b', '', clean_text).strip()
    clean_text = re.sub(r'\s+', ' ', clean_text).title()
    name = clean_text if clean_text else f"Item {found_category.capitalize()}"

    return {
        "intent": "add",
        "name": name,
        "category": found_category,
        "color": found_color,
        "style": found_style
    }

def parse_recommend_instruction(text: str):
    # Detect occasion / style
    occasions = ["formal", "kasual", "kerja", "interview", "pesta", "olahraga", "hangout", "streetwear"]
    found_occasion = "kasual"
    for occ in occasions:
        if occ in text:
            found_occasion = occ
            break

    return {
        "intent": "recommend",
        "occasion": found_occasion,
        "raw": text
    }

def parse_schedule_instruction(text: str):
    # Detect date keyword
    date_str = "hari ini"
    if "besok" in text:
        date_str = "besok"
    elif "lusa" in text:
        date_str = "lusa"

    return {
        "intent": "schedule",
        "date_target": date_str,
        "raw": text
    }

def parse_delete_instruction(text: str):
    match = re.search(r'\d+', text)
    item_id = int(match.group(0)) if match else None
    return {
        "intent": "delete",
        "item_id": item_id,
        "raw": text
    }

def parse_status_instruction(text: str):
    match = re.search(r'\d+', text)
    item_id = int(match.group(0)) if match else None

    status = "laundry"
    if "bersih" in text or "available" in text:
        status = "available"
    elif "kotor" in text or "cuci" in text or "laundry" in text:
        status = "laundry"

    return {
        "intent": "status",
        "item_id": item_id,
        "new_status": status,
        "raw": text
    }

