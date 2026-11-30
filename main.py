"""
SellerFlow AI — Full Multimodal Backend API (Steps 1 to 6).

Provides end-to-end AI workflow for crafts, decor, & festive e-commerce sellers:
1. Image Generation (FLUX.1-schnell via HuggingFace)
2. Photo Classification (CLIP via HuggingFace)
3. Multi-platform Caption Generation (Instagram, WhatsApp, Product Listing)
4. End-to-End Pipeline Wiring (Upload photo -> Classify -> Match Festival -> Gen Image -> Gen Captions -> DB Store)
5. Festival Calendar Logic & Recommendations
6. Persistent History Storage & Cost Tracking Analytics

Run:
    uvicorn main:app --reload --port 8000
"""

import os
import time
import base64
import requests
from typing import Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from dotenv import load_dotenv
from xml.sax.saxutils import escape

load_dotenv()

import festival_engine
import caption_engine
import storage_engine
import whatsapp_engine

app = FastAPI(
    title="SellerFlow AI - Multimodal E-Commerce Pipeline",
    version="2.0.0",
    description="AI visual generation, item classification, marketing caption generator, festival calendar, and cost tracking."
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows localhost:3000 and any origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HF_TOKEN = os.environ.get("HF_TOKEN")
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here" else {}

GENERATION_MODEL_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
CLASSIFICATION_MODEL_URL = "https://api-inference.huggingface.co/models/openai/clip-vit-base-patch32"

STYLE_PROMPTS = {
    "festive": "warm golden festive lighting, marigold and diya decor background, professional product photography, high detail",
    "minimal": "clean white minimal studio background, soft even lighting, professional product photography, high detail",
    "vibrant": "vibrant colorful backdrop, bold saturated colors, professional product photography, high detail",
    "editorial": "luxury editorial aesthetic, moody dramatic warm shadow lighting, velvet backdrop, high detail"
}

CANDIDATE_LABELS = [
    "artificial flower arrangement",
    "handmade peacock decoration",
    "wall hanging decor",
    "diya or candle holder",
    "rangoli decoration piece",
    "gift hamper",
    "jewelry or accessory",
    "home decor showpiece",
    "other handmade craft item",
]

# ---------------------------------------------------------------------------
# Models & Schemas
# ---------------------------------------------------------------------------

class GenerateRequest(BaseModel):
    item_description: str
    style: str = "festive"


class CaptionRequest(BaseModel):
    item_title: str
    festival_name: str = "Festive Season"
    style: str = "festive"
    hashtags: Optional[list] = None


class WhatsAppSimulateRequest(BaseModel):
    incoming_text: Optional[str] = None
    image_base64: Optional[str] = None
    sender_phone: str = "+919876543210"
    style: str = "festive"


# ---------------------------------------------------------------------------
# Step 1: Image Generation Endpoint
# ---------------------------------------------------------------------------

@app.post("/generate")
def generate_image(req: GenerateRequest):
    if req.style not in STYLE_PROMPTS:
        style_prompt = STYLE_PROMPTS["festive"]
    else:
        style_prompt = STYLE_PROMPTS[req.style]

    if not HF_TOKEN or HF_TOKEN == "your_huggingface_token_here":
        raise HTTPException(
            status_code=400,
            detail="HF_TOKEN is not configured in .env file. Please add your free Hugging Face token.",
        )

    prompt = f"{req.item_description}, {style_prompt}"

    try:
        response = requests.post(
            GENERATION_MODEL_URL,
            headers=HEADERS,
            json={"inputs": prompt},
            timeout=60,
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Could not reach Hugging Face: {e}")

    if response.status_code == 503:
        raise HTTPException(
            status_code=503,
            detail="Model is loading on Hugging Face free tier (cold start). Try again in 20 seconds.",
        )
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    image_b64 = base64.b64encode(response.content).decode("utf-8")
    return {"prompt_used": prompt, "style": req.style, "image_base64": image_b64}


# ---------------------------------------------------------------------------
# Step 2: Item Classification Endpoint
# ---------------------------------------------------------------------------

@app.post("/classify")
async def classify_item(file: UploadFile = File(...)):
    if not HF_TOKEN or HF_TOKEN == "your_huggingface_token_here":
        raise HTTPException(
            status_code=400,
            detail="HF_TOKEN is not configured in .env file. Please add your free Hugging Face token.",
        )

    image_bytes = await file.read()
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    try:
        response = requests.post(
            CLASSIFICATION_MODEL_URL,
            headers=HEADERS,
            json={
                "inputs": image_b64,
                "parameters": {"candidate_labels": CANDIDATE_LABELS},
            },
            timeout=60,
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Could not reach Hugging Face: {e}")

    if response.status_code == 503:
        raise HTTPException(
            status_code=503,
            detail="Classification model is loading on Hugging Face free tier. Try again in 20 seconds.",
        )
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    result = response.json()
    if isinstance(result, list) and result:
        top = result[0]
        return {
            "top_label": top.get("label"),
            "confidence": round(top.get("score", 0.0), 3),
            "all_scores": result,
        }
    return {"raw_response": result}


# ---------------------------------------------------------------------------
# Step 3: Caption Generation Endpoint
# ---------------------------------------------------------------------------

@app.post("/caption")
def generate_captions_endpoint(req: CaptionRequest):
    captions = caption_engine.generate_captions(
        item_title=req.item_title,
        festival_name=req.festival_name,
        style=req.style,
        custom_hashtags=req.hashtags,
    )
    return captions


# ---------------------------------------------------------------------------
# Step 5: Festival Calendar & Recommendation Endpoint
# ---------------------------------------------------------------------------

@app.get("/festivals")
def get_festivals():
    upcoming = festival_engine.get_upcoming_festivals()
    return {
        "count": len(upcoming),
        "upcoming_festivals": upcoming,
        "nearest_festival": upcoming[0] if upcoming else None,
    }


# ---------------------------------------------------------------------------
# Step 4: End-to-End Pipeline Endpoint (Photo/Description -> Full Package)
# ---------------------------------------------------------------------------

@app.post("/pipeline")
async def run_full_pipeline(
    file: Optional[UploadFile] = File(None),
    description: Optional[str] = Form(None),
    style: str = Form("festive"),
    festival_id: Optional[str] = Form(None),
):
    start_time = time.time()
    detected_category = "handcrafted item"
    confidence = 1.0

    # 1. Classification (if file provided)
    if file:
        image_bytes = await file.read()
        image_b64_input = base64.b64encode(image_bytes).decode("utf-8")
        if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here":
            try:
                clf_res = requests.post(
                    CLASSIFICATION_MODEL_URL,
                    headers=HEADERS,
                    json={
                        "inputs": image_b64_input,
                        "parameters": {"candidate_labels": CANDIDATE_LABELS},
                    },
                    timeout=30,
                )
                if clf_res.status_code == 200:
                    clf_json = clf_res.json()
                    if isinstance(clf_json, list) and clf_json:
                        detected_category = clf_json[0].get("label", detected_category)
                        confidence = round(clf_json[0].get("score", 1.0), 3)
            except Exception:
                pass

    item_desc = description if description else detected_category

    # 2. Match Festival
    matched_festival = festival_engine.match_festival_for_product(detected_category, festival_id or style)
    festival_name = matched_festival["name"]

    # 3. Generate Visual Image
    style_text = STYLE_PROMPTS.get(style, matched_festival["theme"])
    prompt = f"{item_desc}, {style_text}"
    generated_image_b64 = ""

    if HF_TOKEN and HF_TOKEN != "your_huggingface_token_here":
        try:
            gen_res = requests.post(
                GENERATION_MODEL_URL,
                headers=HEADERS,
                json={"inputs": prompt},
                timeout=60,
            )
            if gen_res.status_code == 200:
                generated_image_b64 = base64.b64encode(gen_res.content).decode("utf-8")
        except Exception:
            pass

    # 4. Generate Captions
    captions = caption_engine.generate_captions(
        item_title=item_desc,
        festival_name=festival_name,
        style=style,
        custom_hashtags=matched_festival.get("hashtags", []),
    )

    execution_time = round(time.time() - start_time, 2)

    # 5. Store Run in DB
    run_id = storage_engine.save_pipeline_run(
        item_description=item_desc,
        detected_category=detected_category,
        confidence=confidence,
        festival_id=matched_festival["id"],
        festival_name=festival_name,
        style=style,
        prompt_used=prompt,
        image_base64=generated_image_b64,
        captions=captions,
        execution_time_sec=execution_time,
    )

    return {
        "run_id": run_id,
        "status": "success",
        "execution_time_sec": execution_time,
        "detected_category": detected_category,
        "confidence": confidence,
        "matched_festival": matched_festival,
        "style_used": style,
        "prompt_used": prompt,
        "generated_image_base64": generated_image_b64,
        "captions": captions,
        "estimated_cost_usd": 0.00,
        "commercial_cost_saved_usd": 0.05,
    }


# ---------------------------------------------------------------------------
# Step 6: History & Cost Analytics Endpoints
# ---------------------------------------------------------------------------

@app.get("/history")
def get_history(limit: int = 20):
    return storage_engine.get_history(limit=limit)


@app.get("/analytics/costs")
def get_cost_analytics():
    return storage_engine.get_cost_analytics()


# ---------------------------------------------------------------------------
# Step 7: WhatsApp Bot Webhook & Simulator Endpoints
# ---------------------------------------------------------------------------

@app.post("/whatsapp/simulate")
def whatsapp_simulate(req: WhatsAppSimulateRequest):
    """
    Simulates a WhatsApp message from a shopkeeper for testing & frontend web UI.
    """
    image_bytes = None
    if req.image_base64:
        try:
            # Strip header if present
            raw_b64 = req.image_base64.split(",")[-1]
            image_bytes = base64.b64decode(raw_b64)
        except Exception:
            pass

    response = whatsapp_engine.process_whatsapp_message(
        incoming_text=req.incoming_text,
        image_bytes=image_bytes,
        sender_phone=req.sender_phone,
        style=req.style
    )
    return response


@app.get("/whatsapp/webhook")
def whatsapp_verify_webhook(
    hub_mode: Optional[str] = None,
    hub_verify_token: Optional[str] = None,
    hub_challenge: Optional[str] = None
):
    """
    Verification endpoint for Meta WhatsApp Business Cloud API.
    """
    expected_token = os.environ.get("WHATSAPP_VERIFY_TOKEN", "sellerflow_secret_token")
    if hub_mode == "subscribe" and hub_verify_token == expected_token:
        try:
            return int(hub_challenge)
        except (ValueError, TypeError):
            return hub_challenge
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@app.post("/whatsapp/webhook")
async def whatsapp_meta_webhook(data: dict):
    """
    Webhook handler for incoming Meta WhatsApp Cloud API messages.
    """
    try:
        entry = data.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])

        if not messages:
            return {"status": "no_messages"}

        msg = messages[0]
        sender = msg.get("from", "Shopkeeper")
        msg_type = msg.get("type", "text")
        
        text_body = None
        if msg_type == "text":
            text_body = msg.get("text", {}).get("body")
        elif msg_type == "interactive":
            text_body = msg.get("interactive", {}).get("button_reply", {}).get("title")

        response = whatsapp_engine.process_whatsapp_message(
            incoming_text=text_body,
            sender_phone=sender
        )
        return {"status": "success", "reply": response}
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.post("/whatsapp/twilio")
async def whatsapp_twilio_webhook(
    Body: Optional[str] = Form(None),
    From: Optional[str] = Form("Shopkeeper"),
    MediaUrl0: Optional[str] = Form(None)
):
    """
    Webhook handler for Twilio for WhatsApp API.
    """
    image_bytes = None
    if MediaUrl0:
        try:
            res = requests.get(MediaUrl0, timeout=10)
            if res.status_code == 200:
                image_bytes = res.content
        except Exception:
            pass

    bot_res = whatsapp_engine.process_whatsapp_message(
        incoming_text=Body,
        image_bytes=image_bytes,
        sender_phone=From
    )

    twiml_reply = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Response>'
        f'<Message><Body>{escape(bot_res.get("reply_text") or "")}</Body></Message>'
        '</Response>'
    )
    return Response(content=twiml_reply, media_type="application/xml")


# ---------------------------------------------------------------------------
# System Health Check
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "SellerFlow AI Multimodal Platform & WhatsApp Bot",
        "hf_token_configured": bool(HF_TOKEN and HF_TOKEN != "your_huggingface_token_here"),
        "whatsapp_bot_enabled": True,
        "version": "2.0.0",
    }
