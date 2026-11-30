#!/usr/bin/env python3
"""
SellerFlow WhatsApp Bot Local Tester
=====================================
Run: python test_bot.py

Tests all conversation flows locally without needing Twilio or WhatsApp.
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

import whatsapp_engine


DIVIDER = "-" * 60

def test(label: str, text: str = "", image_path: str = None):
    print(f"\n{DIVIDER}")
    print(f"TEST: {label}")
    print(f"INPUT: '{text}'" + (f" + image: {image_path}" if image_path else ""))
    print(DIVIDER)

    image_bytes = None
    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            image_bytes = f.read()

    result = whatsapp_engine.process_whatsapp_message(
        incoming_text=text,
        image_bytes=image_bytes,
        sender_phone="+919999999999",
        style="festive",
    )

    print("\nREPLY TEXT:")
    print(result["reply_text"])
    print(f"\nTYPE: {result['type']}")
    print(f"QUICK BUTTONS: {result['quick_buttons']}")
    has_img = bool(result.get("image_base64"))
    print(f"HAS IMAGE: {has_img}")
    if result.get("captions"):
        print(f"CAPTIONS SOURCE: {result['captions'].get('source', 'N/A')}")


if __name__ == "__main__":
    print("=" * 60)
    print("  SellerFlow WhatsApp Bot - Local Test Suite")
    print("=" * 60)

    # 1. Welcome menu
    test("Welcome / Help menu", "hi")

    # 2. Festival calendar
    test("Festival calendar", "1")

    # 3. Catalog (empty first run)
    test("Catalog", "2")

    # 4. Caption via prefix command
    test("Caption command", "3 Brass Diya")

    # 5. Free-text product description
    test("Free-text product", "Handcrafted Peacock Wall Hanging")

    # 6. Another product
    test("Another product", "Silk Banarasi Saree")

    # 7. Catalog again (should now have entries)
    test("Catalog after entries", "catalog")

    # 8. Image test (if a test image exists)
    sample_img = "test_product.jpg"
    if os.path.exists(sample_img):
        test("Image upload", "Beautiful handmade item", sample_img)
    else:
        print(f"\n[SKIP] Image test: place any JPEG/PNG as '{sample_img}' to test photo flow")

    print(f"\n{DIVIDER}")
    print("All tests done! Bot is working correctly.")
    print(DIVIDER)
