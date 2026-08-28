from sqlalchemy.orm import Session
from .database import ClothingItem
import random

NEUTRAL_COLORS = {"hitam", "putih", "abu-abu", "abu", "navy", "coklat"}

def is_color_compatible(color1: str, color2: str) -> bool:
    """Check if two colors are aesthetically compatible."""
    c1, c2 = color1.lower(), color2.lower()
    # Neutral colors match almost everything
    if c1 in NEUTRAL_COLORS or c2 in NEUTRAL_COLORS:
        return True
    # Same color family
    if c1 == c2:
        return True
    return False

def get_recommendation(session: Session, occasion: str = "kasual"):
    # Fetch available items only
    items = session.query(ClothingItem).filter(ClothingItem.status == "available").all()

    if not items:
        return None, "Lemari masih kosong atau semua pakaian sedang dicuci! Tambahkan pakaian terlebih dahulu."

    # Filter by style/occasion mapping
    style_map = {
        "formal": "formal",
        "interview": "formal",
        "kerja": "formal",
        "kasual": "kasual",
        "hangout": "kasual",
        "streetwear": "streetwear",
        "olahraga": "sporty",
        "pesta": "formal"
    }
    target_style = style_map.get(occasion.lower(), "kasual")

    # Group by category
    atasan = [i for i in items if i.category == "atasan"]
    bawahan = [i for i in items if i.category == "bawahan"]
    outer = [i for i in items if i.category == "outer"]
    sepatu = [i for i in items if i.category == "sepatu"]
    aksesoris = [i for i in items if i.category == "aksesoris"]

    if not atasan or not bawahan:
        return None, "Butuh minimal 1 Atasan dan 1 Bawahan yang tersedia di lemari untuk membuat rekomendasi outfit!"

    # Pick top matching target style if possible
    atasan_matching = [i for i in atasan if i.style == target_style]
    chosen_atasan = random.choice(atasan_matching) if atasan_matching else random.choice(atasan)

    # Pick bottom matching target style and color compatible with top
    bawahan_pool = [i for i in bawahan if i.style == target_style] or bawahan
    compatible_bawahan = [i for i in bawahan_pool if is_color_compatible(chosen_atasan.color, i.color)]
    chosen_bawahan = random.choice(compatible_bawahan) if compatible_bawahan else random.choice(bawahan_pool)

    # Optional items
    outer_pool = [i for i in outer if i.style == target_style] or outer
    chosen_outer = random.choice(outer_pool) if outer_pool and random.random() > 0.5 else None

    sepatu_pool = [i for i in sepatu if i.style == target_style] or sepatu
    chosen_sepatu = random.choice(sepatu_pool) if sepatu_pool else None

    aksesori_pool = [i for i in aksesoris if i.style == target_style] or aksesoris
    chosen_aksesori = random.choice(aksesori_pool) if aksesoris and random.random() > 0.6 else None

    outfit_items = [chosen_atasan, chosen_bawahan]
    if chosen_outer:
        outfit_items.append(chosen_outer)
    if chosen_sepatu:
        outfit_items.append(chosen_sepatu)
    if chosen_aksesori:
        outfit_items.append(chosen_aksesori)

    outfit_name = f"{target_style.capitalize()} Look untuk {occasion.capitalize()}"

    return {
        "name": outfit_name,
        "occasion": occasion,
        "items": outfit_items
    }, None

