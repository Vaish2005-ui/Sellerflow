"""
SellerFlow AI — Step 3: Caption Generation Engine.

Generates high-converting multi-platform social media & e-commerce copy:
- Instagram Post (with emojis, benefits, CTA, targeted hashtags)
- WhatsApp Broadcast Message (direct sales copy)
- E-commerce Product Listing (title, key features, tags)

Uses Hugging Face LLM API when available with a smart local template generator
fallback for zero latency and 100% reliability.
"""

import os
import requests
from typing import Dict, Any, List

HF_TOKEN = os.environ.get("HF_TOKEN")
TEXT_MODEL_URL = "https://api-inference.huggingface.co/models/Qwen/Qwen2.5-72B-Instruct"

PLATFORM_PROMPTS = {
    "instagram": "Write a high-converting Instagram caption with emojis, key selling points, price placeholder [₹XXX], a call-to-action to DM/Link in Bio, and 8 relevant hashtags.",
    "whatsapp": "Write a friendly, persuasive WhatsApp broadcast message for customers with price placeholder [₹XXX] and order CTA.",
    "listing": "Write an e-commerce product title and 3 bullet points highlighting handcrafted quality.",
}


def _generate_template_caption(item_title: str, festival_name: str, style: str, hashtags: List[str]) -> Dict[str, str]:
    """Fallback generator that creates high-converting structured captions without API delay."""
    tag_str = " ".join(hashtags) if hashtags else "#Handcrafted #HomeDecor #ShopSmall #HandmadeWithLove"
    
    instagram = (
        f"✨ Bring home the festive magic! ✨\n\n"
        f"Elevate your celebrations with our exquisite {item_title}. "
        f"Designed to add warmth, tradition, and handcrafted elegance to your space during {festival_name}.\n\n"
        f"🌸 Why You'll Love It:\n"
        f"• 100% Handcrafted by skilled Indian artisans\n"
        f"• Premium finish & vibrant festive aesthetic\n"
        f"• Perfect for home decor or thoughtful gifting\n\n"
        f"💰 Special Festive Price: [₹XXX]\n"
        f"📦 Limited stock available for {festival_name}!\n\n"
        f"👇 How to Order:\n"
        f"💬 Send us a DM or click the link in bio to place your order now!\n\n"
        f"{tag_str} #{festival_name.replace(' ', '')} #HandmadeIndia"
    )

    whatsapp = (
        f"🪔 *Festive Special Alert!* 🪔\n\n"
        f"Hi there! Check out our newest arrival for {festival_name}: *{item_title}* 🎉\n\n"
        f"Handmade with love to brighten up your home celebrations.\n\n"
        f"✨ *Key Highlights:*\n"
        f"- Premium artisanal quality\n"
        f"- Elegant {style} finish\n"
        f"- Perfect gift for family & friends\n\n"
        f"🏷️ *Festive Offer Price:* [₹XXX]\n\n"
        f"📲 Reply to this message to book yours before stock runs out!"
    )

    listing = (
        f"Title: Premium Handcrafted {item_title.title()} - {festival_name} Decor\n\n"
        f"Bullet Points:\n"
        f"1. ARTISANAL CRAFTSMANSHIP: Meticulously designed {item_title} featuring vibrant colors and durable materials.\n"
        f"2. FESTIVE DECOR & GIFTING: Ideal centerpiece for {festival_name}, housewarmings, and festive gifting.\n"
        f"3. READY TO DISPLAY: Brings instant festive warmth and traditional charm to any room.\n\n"
        f"Keywords: {item_title}, {festival_name} decor, handmade craft, home decor showpiece"
    )

    return {
        "instagram": instagram,
        "whatsapp": whatsapp,
        "listing": listing,
    }


def generate_captions(
    item_title: str,
    festival_name: str = "Festive Season",
    style: str = "festive",
    custom_hashtags: List[str] = None,
) -> Dict[str, Any]:
    """
    Generates structured multi-platform captions.
    Attempts Hugging Face API call if configured, otherwise uses template engine.
    """
    if custom_hashtags is None:
        custom_hashtags = ["#Handmade", "#FestiveVibes", "#HomeDecor", "#HandcraftedWithLove"]

    headers = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here" else None

    # Try HF LLM API if valid token exists
    if headers:
        try:
            prompt = (
                f"Product: {item_title}\nOccasion: {festival_name}\nStyle: {style}\n\n"
                f"Write an Instagram caption for this product with emojis, bullet points, price placeholder [₹XXX], and hashtags."
            )
            res = requests.post(
                TEXT_MODEL_URL,
                headers=headers,
                json={"inputs": prompt, "parameters": {"max_new_tokens": 250}},
                timeout=15,
            )
            if res.status_code == 200:
                data = res.json()
                if isinstance(data, list) and len(data) > 0 and "generated_text" in data[0]:
                    llm_text = data[0]["generated_text"].replace(prompt, "").strip()
                    fallback = _generate_template_caption(item_title, festival_name, style, custom_hashtags)
                    return {
                        "source": "huggingface_llm",
                        "instagram": llm_text,
                        "whatsapp": fallback["whatsapp"],
                        "listing": fallback["listing"],
                    }
        except Exception:
            pass  # Fail gracefully to template engine

    # Fallback to local template generator
    captions = _generate_template_caption(item_title, festival_name, style, custom_hashtags)
    return {
        "source": "sellerflow_template_engine",
        "instagram": captions["instagram"],
        "whatsapp": captions["whatsapp"],
        "listing": captions["listing"],
    }
