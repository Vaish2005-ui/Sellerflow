"""
SellerFlow AI — Step 6: SQLite Storage & Cost Tracking Module.

Provides persistent database storage for pipeline execution history,
generated assets, model usage logs, and ROI/cost tracking metrics.
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "sellerflow.db")


def init_db():
    """Initializes the SQLite database tables if they do not exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pipeline_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        item_description TEXT,
        detected_category TEXT,
        confidence REAL,
        festival_id TEXT,
        festival_name TEXT,
        style TEXT,
        prompt_used TEXT,
        image_base64 TEXT,
        captions_json TEXT,
        estimated_cost_usd REAL,
        commercial_cost_saved_usd REAL,
        execution_time_sec REAL
    )
    """)

    conn.commit()
    conn.close()


def save_pipeline_run(
    item_description: str,
    detected_category: str,
    confidence: float,
    festival_id: str,
    festival_name: str,
    style: str,
    prompt_used: str,
    image_base64: str,
    captions: Dict[str, Any],
    execution_time_sec: float = 1.5,
) -> int:
    """
    Saves a pipeline execution record into SQLite.
    HF Inference API Free Tier cost is $0.00.
    Commercial equivalent baseline: $0.04 (DALL-E 3 image) + $0.01 (GPT-4o mini text/vision) = $0.05 per run.
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    created_at = datetime.now().isoformat()
    estimated_cost_usd = 0.00  # HF Free Tier
    commercial_cost_saved_usd = 0.05  # Standard commercial API savings baseline per run

    cursor.execute(
        """
        INSERT INTO pipeline_runs (
            created_at, item_description, detected_category, confidence,
            festival_id, festival_name, style, prompt_used, image_base64,
            captions_json, estimated_cost_usd, commercial_cost_saved_usd, execution_time_sec
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            created_at,
            item_description,
            detected_category,
            confidence,
            festival_id,
            festival_name,
            style,
            prompt_used,
            image_base64,
            json.dumps(captions),
            estimated_cost_usd,
            commercial_cost_saved_usd,
            execution_time_sec,
        ),
    )

    run_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return run_id


def get_history(limit: int = 20) -> List[Dict[str, Any]]:
    """Returns past pipeline runs ordered by creation date descending."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, created_at, item_description, detected_category, confidence,
               festival_id, festival_name, style, prompt_used, image_base64,
               captions_json, estimated_cost_usd, commercial_cost_saved_usd, execution_time_sec
        FROM pipeline_runs
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )

    rows = cursor.fetchall()
    results = []
    for r in rows:
        item = dict(r)
        if item.get("captions_json"):
            try:
                item["captions"] = json.loads(item["captions_json"])
            except Exception:
                item["captions"] = {}
        else:
            item["captions"] = {}
        results.append(item)

    conn.close()
    return results


def get_cost_analytics() -> Dict[str, Any]:
    """Computes total runs, estimated HF cost ($0.00), and total commercial money saved."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*), COALESCE(SUM(estimated_cost_usd), 0), COALESCE(SUM(commercial_cost_saved_usd), 0)
        FROM pipeline_runs
    """)

    total_runs, total_cost_usd, total_saved_usd = cursor.fetchone()
    conn.close()

    return {
        "total_runs": total_runs,
        "hf_actual_cost_usd": round(total_cost_usd, 4),
        "commercial_cost_saved_usd": round(total_saved_usd, 2),
        "avg_cost_per_run_usd": 0.00,
        "models_used": [
            {"step": "Classification", "model": "openai/clip-vit-base-patch32", "cost": "$0.00 (HF Inference)"},
            {"step": "Image Generation", "model": "black-forest-labs/FLUX.1-schnell", "cost": "$0.00 (HF Inference)"},
            {"step": "Caption AI", "model": "SellerFlow Hybrid LLM/Template Engine", "cost": "$0.00 (Local/HF)"},
        ],
    }


# Run DB initialization on module load
init_db()
