"""
SellerFlow AI — Step 5: Festival Calendar & Seasonal Event Engine.

Provides date-aware festival recommendations, marketing themes,
background style prompts, and seasonal hashtag suggestions tailored
for decor, crafts, and festive e-commerce sellers.
"""

from datetime import datetime, date
from typing import List, Dict, Any

# Dynamic + fixed holiday reference data for major Indian & Global shopping seasons
FESTIVALS_DATA = [
    {
        "id": "diwali",
        "name": "Diwali & Dhanteras",
        "month": 11,
        "approx_day": 1,
        "category": "Festive Decor & Lighting",
        "theme": "warm golden festive lighting, marigold garlands, diya brass oil lamps background, luxury festive setup",
        "color_palette": ["#FFB800", "#FF5C00", "#7E00B4", "#FFD700"],
        "marketing_angle": "Illuminate your homes with hand-crafted elegance this Diwali! Special festive offers live.",
        "hashtags": ["#DiwaliDecor", "#FestiveVibes", "#HandmadeDiwali", "#IndianCrafts", "#DiwaliGifts"],
    },
    {
        "id": "navratri",
        "name": "Navratri & Durga Puja",
        "month": 10,
        "approx_day": 12,
        "category": "Ethnic & Puja Essentials",
        "theme": "vibrant traditional Indian backdrop, royal blue and magenta decor, festive floral setup",
        "color_palette": ["#E60067", "#8A00C2", "#FF9900", "#00A896"],
        "marketing_angle": "Celebrate 9 nights of vibrant traditions with exclusive handmade artisanal decor!",
        "hashtags": ["#NavratriSpecial", "#DurgaPujaDecor", "#EthnicVibes", "#HandmadeWithLove"],
    },
    {
        "id": "karwa_chauth",
        "name": "Karwa Chauth",
        "month": 10,
        "approx_day": 20,
        "category": "Gifting & Ritual Items",
        "theme": "ethereal moonlight glow, red organza backdrop, gold filigree elements, romantic festive photography",
        "color_palette": ["#C70039", "#FFD700", "#900C3F", "#581845"],
        "marketing_angle": "Gift your loved ones timeless festive elegance for Karwa Chauth.",
        "hashtags": ["#KarwaChauthGifts", "#HandcraftedLove", "#FestiveGifting"],
    },
    {
        "id": "christmas",
        "name": "Christmas & Year-End",
        "month": 12,
        "approx_day": 25,
        "category": "Winter & Holiday Decor",
        "theme": "cozy holiday lighting, pine cones and subtle glitter background, warm festive atmosphere",
        "color_palette": ["#D62828", "#003049", "#FDF0D5", "#669BBC"],
        "marketing_angle": "Wrap up the year with cozy handmade holiday decorations & festive hampers!",
        "hashtags": ["#ChristmasDecor", "#HolidayGifts", "#HandmadeChristmas", "#YearEndSale"],
    },
    {
        "id": "new_year",
        "name": "New Year 2026",
        "month": 1,
        "approx_day": 1,
        "category": "Celebration & Gifting",
        "theme": "sparkling champagne gold backdrop, bokeh lights, sleek modern festive presentation",
        "color_palette": ["#D4AF37", "#111111", "#E5E5E5", "#00B4D8"],
        "marketing_angle": "Start the New Year with fresh aesthetics and handcrafted charm!",
        "hashtags": ["#NewYearVibes", "#HomeMakeover", "#HandmadeShowpiece"],
    },
    {
        "id": "valentine",
        "name": "Valentine's Week",
        "month": 2,
        "approx_day": 14,
        "category": "Romantic Gifting",
        "theme": "soft pastel pink and rose gold aesthetic, gentle floral background, warm romantic lighting",
        "color_palette": ["#FF4D6D", "#FF758F", "#FFB3C1", "#590D22"],
        "marketing_angle": "Thoughtful, handcrafted gifts that speak straight from the heart.",
        "hashtags": ["#ValentinesGifts", "#HandmadeLove", "#GiftIdeas"],
    },
    {
        "id": "holi",
        "name": "Holi Festival of Colors",
        "month": 3,
        "approx_day": 14,
        "category": "Spring & Vibrant Collections",
        "theme": "burst of cheerful gulal color powder background, bright sunny lighting, joyful spring aesthetic",
        "color_palette": ["#FF007F", "#7B2CBF", "#00F5D4", "#FFEE58"],
        "marketing_angle": "Add a splash of vibrant handcrafted joy to your home this Holi season!",
        "hashtags": ["#HoliSpecial", "#VibrantDecor", "#SpringCrafts", "#ColorYourHome"],
    },
    {
        "id": "raksha_bandhan",
        "name": "Raksha Bandhan",
        "month": 8,
        "approx_day": 15,
        "category": "Festive hampers & Accessories",
        "theme": "silk ribbon and pooja thali aesthetic backdrop, soft warm lighting, handcrafted detail emphasis",
        "color_palette": ["#FF5722", "#E91E63", "#FFC107", "#4CAF50"],
        "marketing_angle": "Celebrate sibling bonds with unique handmade Rakhi hampers & keepsake gifts.",
        "hashtags": ["#RakhiGifts", "#RakshaBandhan", "#HandmadeHampers"],
    },
    {
        "id": "wedding_season",
        "name": "Indian Wedding Season",
        "month": 11,
        "approx_day": 15,
        "category": "Royal Decor & Favors",
        "theme": "opulent marigold and golden drape background, royal palace aesthetic, high-end product lighting",
        "color_palette": ["#900C3F", "#FFD700", "#C70039", "#2B1B17"],
        "marketing_angle": "Exquisite handcrafted wedding decor & return gifts for your special celebrations!",
        "hashtags": ["#WeddingFavors", "#RoyalDecor", "#BridalGifts", "#HandmadeWedding"],
    },
]


def get_upcoming_festivals(current_date: date = None) -> List[Dict[str, Any]]:
    """
    Returns a sorted list of upcoming festivals based on days remaining from current_date.
    """
    if current_date is None:
        current_date = date.today()

    current_year = current_date.year
    results = []

    for f in FESTIVALS_DATA:
        # Calculate target date for current year or next year
        try:
            target_date = date(current_year, f["month"], min(f["approx_day"], 28))
        except ValueError:
            target_date = date(current_year, f["month"], 15)

        if target_date < current_date:
            target_date = date(current_year + 1, f["month"], min(f["approx_day"], 28))

        days_until = (target_date - current_date).days

        results.append({
            "id": f["id"],
            "name": f["name"],
            "target_date": target_date.strftime("%Y-%m-%d"),
            "days_until": days_until,
            "category": f["category"],
            "theme": f["theme"],
            "color_palette": f["color_palette"],
            "marketing_angle": f["marketing_angle"],
            "hashtags": f["hashtags"],
            "is_active_now": days_until <= 30,
        })

    # Sort by days until festival
    results.sort(key=lambda x: x["days_until"])
    return results


def match_festival_for_product(category: str, user_style: str = "festive") -> Dict[str, Any]:
    """
    Selects the most appropriate festival context based on category and style preference.
    """
    upcoming = get_upcoming_festivals()
    # Default to the nearest upcoming festival within 60 days, or nearest overall
    nearest = upcoming[0] if upcoming else FESTIVALS_DATA[0]

    # If style explicitly matches a festival, find it
    for u in upcoming:
        if user_style.lower() in u["name"].lower() or user_style.lower() == u["id"]:
            return u

    return nearest
