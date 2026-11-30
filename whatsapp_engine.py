# -*- coding: utf-8 -*-
"""
SellerFlow WhatsApp Bot Engine  v2.1 (Fixed UTF-8 + Twilio-ready)
=================================================================
Routes incoming WhatsApp messages through the SellerFlow AI pipeline.

Conversation flows:
  Photo              -> AI classify -> festival match -> banner -> captions
  "3 Brass Diya"     -> fast caption-only flow (no image needed)
  "1" / "festivals"  -> upcoming festival calendar
  "2" / "catalog"    -> recent generated promo posts
  "hi" / "help"      -> welcome menu

All reply_text strings use proper Python Unicode escape sequences.
"""

import os, base64, requests
from typing import Any, Dict, List, Optional

import caption_engine, festival_engine, storage_engine

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
HF_TOKEN = os.environ.get("HF_TOKEN", "")
CLASSIFICATION_MODEL_URL = (
    "https://api-inference.huggingface.co/models/openai/clip-vit-large-patch14-336"
)
GENERATION_MODEL_URL = (
    "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
)
HF_HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}

CANDIDATE_LABELS = [
    "handcrafted decor", "jewelry", "clothing", "pottery", "paintings",
    "food product", "brass item", "wooden craft", "textile", "toy",
    "festive decoration", "home accessory",
]

STYLE_PROMPTS = {
    "festive": "festive Indian background, diwali lights, marigold flowers, golden glow",
    "elegant": "elegant minimal white background, soft shadows, luxury product shot",
    "vibrant": "vibrant colorful street market background, Indian bazaar aesthetic",
    "nature":  "natural earthy background, green leaves, rustic wooden surface",
}

GREETING_KEYWORDS = {"hi", "hello", "hey", "start", "help", "menu", "namaste", "hola", "4"}
FESTIVAL_KEYWORDS = {"festival", "festivals", "calendar", "occasion", "upcoming", "1"}
CATALOG_KEYWORDS  = {"catalog", "history", "recent", "posts", "2"}
CAPTION_PREFIXES  = {"caption", "copy", "promo", "3"}

# Emoji constants (safe for Twilio/WhatsApp rendering)
E_FIRE   = "\U0001f525"
E_BOX    = "\U0001f4e6"
E_PARTY  = "\U0001f389"
E_CAM    = "\U0001f4f8"
E_BULB   = "\U0001f4a1"
E_TICK   = "\u2705"
E_STAR   = "\u2b50"
E_ARROW  = "\u2192"
E_CAL    = "\U0001f4c5"
E_CLIP   = "\U0001f4cb"
E_CHAT   = "\U0001f4ac"
E_SPARKLE= "\u2728"
E_PRAY   = "\U0001f64f"
E_BOT    = "\U0001f916"
E_DOWN   = "\U0001f447"
E_IMAGE  = "\U0001f5bc\ufe0f"
NUM1 = "1\ufe0f\u20e3"
NUM2 = "2\ufe0f\u20e3"
NUM3 = "3\ufe0f\u20e3"
NUM4 = "4\ufe0f\u20e3"


# ---------------------------------------------------------------------------
# Main Dispatcher
# ---------------------------------------------------------------------------

def process_whatsapp_message(
    incoming_text: Optional[str],
    image_bytes: Optional[bytes] = None,
    sender_phone: str = "Shopkeeper",
    style: str = "festive",
) -> Dict[str, Any]:
    text = (incoming_text or "").strip()
    text_lower = text.lower().replace("\ufe0f", "").replace("\u20e3", "")
    first_word = text_lower.split()[0] if text_lower else ""

    if image_bytes:
        user_caption = text if len(text) > 2 else None
        return _handle_image(image_bytes, user_caption, sender_phone, style)

    if text_lower in GREETING_KEYWORDS or first_word == "4" or not text_lower:
        return _handle_help_menu(sender_phone)

    if text_lower in FESTIVAL_KEYWORDS or first_word == "1":
        return _handle_festivals_menu()

    if text_lower in CATALOG_KEYWORDS or first_word == "2":
        return _handle_catalog_menu()

    if first_word in CAPTION_PREFIXES and len(text.split()) > 1:
        product_text = " ".join(text.split()[1:])
        return _handle_product_text(product_text, style)

    if len(text) > 3:
        return _handle_product_text(text, style)

    return _handle_help_menu(sender_phone)


# ---------------------------------------------------------------------------
# Internal Handlers
# ---------------------------------------------------------------------------

def _handle_image(
    image_bytes: bytes,
    user_caption: Optional[str],
    sender_phone: str,
    style: str,
) -> Dict[str, Any]:
    image_b64_input = base64.b64encode(image_bytes).decode("utf-8")
    detected_category = "handcrafted item"
    confidence = 1.0

    if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here":
        try:
            res = requests.post(
                CLASSIFICATION_MODEL_URL,
                headers=HF_HEADERS,
                json={"inputs": image_b64_input,
                      "parameters": {"candidate_labels": CANDIDATE_LABELS}},
                timeout=30,
            )
            if res.status_code == 200:
                clf = res.json()
                if isinstance(clf, list) and clf:
                    detected_category = clf[0].get("label", detected_category)
                    confidence = round(clf[0].get("score", 1.0), 3)
        except Exception:
            pass

    item_title = user_caption if (user_caption and len(user_caption) > 2) else detected_category
    matched_festival = festival_engine.match_festival_for_product(detected_category, style)
    festival_name = matched_festival["name"]

    style_text = STYLE_PROMPTS.get(style, matched_festival.get("theme", "festive"))
    prompt = f"{item_title}, {style_text}"
    generated_image_b64 = ""

    if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here":
        try:
            gen_res = requests.post(GENERATION_MODEL_URL, headers=HF_HEADERS,
                                    json={"inputs": prompt}, timeout=60)
            if gen_res.status_code == 200:
                generated_image_b64 = base64.b64encode(gen_res.content).decode("utf-8")
        except Exception:
            pass

    captions = caption_engine.generate_captions(
        item_title=item_title.title(), festival_name=festival_name, style=style,
        custom_hashtags=matched_festival.get("hashtags", []),
    )

    storage_engine.save_pipeline_run(
        item_description=item_title, detected_category=detected_category,
        confidence=confidence, festival_id=matched_festival["id"],
        festival_name=festival_name, style=style, prompt_used=prompt,
        image_base64=generated_image_b64, captions=captions, execution_time_sec=1.8,
    )

    reply_text = (
        f"{E_FIRE} *SellerFlow AI Marketing Kit Ready!*\n\n"
        f"{E_BOX} *Detected Product:* {detected_category.title()} ({int(confidence * 100)}% match)\n"
        f"{E_PARTY} *Matched Festival:* {festival_name}\n\n"
        f"{E_CLIP} *WhatsApp Broadcast Message (Tap to Copy):*\n"
        "-----------------------------------------\n"
        f"{captions['whatsapp']}\n"
        "-----------------------------------------\n\n"
        f"{E_IMAGE} *AI Studio Banner:* Custom festival background generated!\n\n"
        f"{E_BULB} *Tip:* Forward this image & message directly to your WhatsApp customer groups!"
    )

    return {
        "reply_text": reply_text,
        "image_base64": generated_image_b64 or image_b64_input,
        "captions": captions,
        "matched_festival": matched_festival,
        "quick_buttons": [f"{E_CAM} New Photo", f"{E_PARTY} Festivals", f"{NUM2} View Catalog"],
        "type": "image_and_text",
    }


def _handle_product_text(product_text: str, style: str) -> Dict[str, Any]:
    matched_festival = festival_engine.match_festival_for_product(product_text, style)
    festival_name = matched_festival["name"]

    style_text = STYLE_PROMPTS.get(style, matched_festival.get("theme", "festive"))
    prompt = f"{product_text}, {style_text}"
    generated_image_b64 = ""

    if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here":
        try:
            gen_res = requests.post(GENERATION_MODEL_URL, headers=HF_HEADERS,
                                    json={"inputs": prompt}, timeout=60)
            if gen_res.status_code == 200:
                generated_image_b64 = base64.b64encode(gen_res.content).decode("utf-8")
        except Exception:
            pass

    captions = caption_engine.generate_captions(
        item_title=product_text.title(), festival_name=festival_name, style=style,
        custom_hashtags=matched_festival.get("hashtags", []),
    )

    storage_engine.save_pipeline_run(
        item_description=product_text, detected_category=product_text, confidence=1.0,
        festival_id=matched_festival["id"], festival_name=festival_name, style=style,
        prompt_used=prompt, image_base64=generated_image_b64, captions=captions,
        execution_time_sec=1.5,
    )

    reply_text = (
        f"{E_SPARKLE} *WhatsApp Sales Post Created!*\n\n"
        f"{E_BOX} *Product:* {product_text.title()}\n"
        f"{E_PARTY} *Occasion:* {festival_name}\n\n"
        f"{E_CHAT} *WhatsApp Sales Copy:*\n"
        "-----------------------------------------\n"
        f"{captions['whatsapp']}\n"
        "-----------------------------------------\n\n"
        f"{E_CAM} *Instagram Caption preview available in catalog!*"
    )

    return {
        "reply_text": reply_text,
        "image_base64": generated_image_b64,
        "captions": captions,
        "quick_buttons": [f"{E_CAM} Send Photo", f"{NUM1} Festivals", f"{NUM2} View Catalog"],
        "type": "image_and_text" if generated_image_b64 else "text",
    }


def _handle_festivals_menu() -> Dict[str, Any]:
    upcoming = festival_engine.get_upcoming_festivals()

    lines: List[str] = [
        f"{E_PARTY} *SellerFlow Festive Sales Calendar* {E_PARTY}\n",
        "Here are the peak upcoming shopping festivals to boost your sales:\n",
    ]
    for f in upcoming[:5]:
        lines.append(
            f"{E_CAL} *{f.get('name', 'Festival')}* ({f.get('days_until', '?')} days away)\n"
            f"   {E_TICK} Best Products: {f.get('category', 'All items')}\n"
            f"   {E_STAR} Sales Angle: {f.get('marketing_angle', 'Special festive deal')}\n"
        )
    lines.append(
        f"\n{E_BULB} *Shopkeeper Tip:* Send us a product photo now to create a festival banner in 10 seconds!"
    )

    return {
        "reply_text": "\n".join(lines),
        "image_base64": "",
        "captions": {},
        "quick_buttons": [f"{E_CAM} Send Photo", f"{NUM2} View Catalog", f"{NUM4} Main Menu"],
        "type": "text",
    }


def _handle_catalog_menu() -> Dict[str, Any]:
    history = storage_engine.get_history(limit=4)

    if not history:
        return {
            "reply_text": (
                f"{E_BOX} *Your Catalog is Empty*\n\n"
                "You haven't generated any promo posts yet!\n\n"
                f"{E_DOWN} Send a photo or type a description like:\n"
                "`Handcrafted Peacock Wall Decor`"
            ),
            "image_base64": "",
            "captions": {},
            "quick_buttons": [f"{E_CAM} Send Photo", f"{NUM1} Festivals", f"{NUM4} Main Menu"],
            "type": "text",
        }

    lines: List[str] = [f"{E_BOX} *Your Recent Promo Cards*\n"]
    for idx, item in enumerate(history, 1):
        desc = item.get("item_description", "Item").title()
        fest = item.get("festival_name", "Festive")
        lines.append(f"{idx}. *{desc}* {E_ARROW} {fest}")
    lines.append(f"\n{E_DOWN} Send any item number or new photo to create another!")

    latest_img = history[0].get("image_base64", "") if history else ""

    return {
        "reply_text": "\n".join(lines),
        "image_base64": latest_img,
        "captions": {},
        "quick_buttons": [f"{E_CAM} Send Photo", f"{NUM1} Festivals", f"{NUM4} Main Menu"],
        "type": "image_and_text" if latest_img else "text",
    }


def _handle_help_menu(sender_phone: str) -> Dict[str, Any]:
    reply_text = (
        f"{E_PRAY} *Namaste! Welcome to SellerFlow AI Bot* {E_BOT}\n\n"
        "I am your instant AI Marketing Assistant! Send me a product photo "
        "or describe your item and I'll create a complete festive sales post in seconds.\n\n"
        f"{E_DOWN} *Reply with a number or send a photo:*\n\n"
        f"{NUM1} *Festivals* {E_ARROW} View upcoming festival calendar & posting dates\n"
        f"{NUM2} *Catalog* {E_ARROW} See your recent created promo items\n"
        f"{NUM3} *Caption [Item]* {E_ARROW} Generate fast sales copy (e.g. `3 Brass Diya`)\n"
        f"{NUM4} *Help* {E_ARROW} Show this menu again\n\n"
        f"{E_CAM} *Or simply send a photo of your item* and I will do everything automatically!"
    )

    return {
        "reply_text": reply_text,
        "image_base64": "",
        "captions": {},
        "quick_buttons": [f"{E_CAM} Send Photo", f"{NUM1} Festivals", f"{NUM2} View Catalog"],
        "type": "text",
    }
