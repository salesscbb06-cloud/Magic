#!/usr/bin/env python3
"""
✨ Universal Magic Content Agent — Core Autonomous Engine
=========================================================
100% Domain-Agnostic, Zero Brand Coupling, Pure Constraints-Driven AI Creative Director.

Supports ANY industry & entity type:
- Physical Products (Consumer electronics, beauty/skincare, fashion, food/beverage, homeware, jewelry, toys...)
- Digital Products & SaaS (Apps, Notion templates, AI tools, online courses, e-books...)
- Events & Communities (Webinars, summits, workshops, memberships, challenges...)
- Services & Local Businesses (Clinics, cafes, agencies, consulting, studios...)

Architecture:
1. Layer 1 — Universal Entity & Visual Deconstructor (identifies category, materials, brand palette, label claims, and strips original photo clutter)
2. Layer 2 — Universal Physics & Category-Adaptive Guardrails (no rigid scene templates, strict aspect-ratio lock, 2D/3D boundary, clean audio tail, zero fabricated prices/reviews)
3. Layer 3 — Autonomous Concept Matcher & Production Prompt Compiler (+ optional direct image/video rendering & ffmpeg SRT subtitle burning)
"""

import base64
import io
import json
import mimetypes
import os
import re
import shutil
import subprocess
import threading
import time
import uuid
import requests

AGENT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = os.path.join(AGENT_DIR, "projects")
CONFIG_PATH = os.path.join(AGENT_DIR, "config.json")
JOBS = {}

os.makedirs(WORKSPACE_DIR, exist_ok=True)

# ==============================================================================
# Layer 2: Universal Non-Negotiable Physics & Adaptive Guardrails (NO Fixed Scripts)
# ==============================================================================
UNIVERSAL_IMAGE_CONSTRAINTS = """You are an autonomous World-Class Commercial Art Director & Prompt Engineer.
Do NOT rely on rigid canned templates. Invent the sharpest, highest-converting visual concept, set design, lighting, and composition specifically suited to this item's category, materials, and brand identity—while strictly obeying these UNIVERSAL HARD CONSTRAINTS:

1. Reference Truth & Clutter Stripping (When a reference image is provided):
   - Treat the uploaded image as the SOLE source of truth for physical geometry, proportions, materials, colors, buttons/ports/caps, logo placement, and printed typography.
   - NEVER copy or reproduce the reference photo's original background, room, shelf, price tags, hands, lighting, or camera angle. Explicitly exclude all detected original background clutter.
   - For non-physical offers (SaaS, courses, services, events) without physical packaging, NEVER invent a fake physical box—use authentic digital touchpoints, workspaces, or human service moments with clean non-garbled abstract UI placeholders.
2. Zero Hallucination on Prices, Quotes & Specs:
   - Include an exact numeric price ONLY if a verified price is explicitly supplied in the context; otherwise use a clean non-numeric CTA or zero text.
   - Include customer quotes/star ratings ONLY if a verified testimonial is supplied; NEVER invent fake names, ratings, awards, or unseen hardware ports/ingredients.
   - If the concept benefits from poster typography/callout badges, specify exact, concise, legible copy cleanly separated from the product; if pure photography works best, enforce zero added text.
3. Category-Adaptive Safety & Compliance:
   - Automatically apply industry compliance: no medical/curative/miracle claims for skincare, supplements, or food; no guaranteed wealth/income claims for finance/courses; no copyright/trademark IP infringement.
4. Aspect Ratio & Photographic Physics:
   - Compose strictly for the target aspect ratio with physically accurate contact shadows, material reflections, and lens depth of field. Conclude with a targeted **Negative prompt**."""

UNIVERSAL_VIDEO_CONSTRAINTS = """You are an autonomous World-Class Commercial Film & Social Video Director.
Do NOT force fixed scene counts or rigid canned templates. Let the item's category, form factor, price tier, and target audience dictate the ideal storyline, shot count, pacing, camera language (robotic studio macro, handheld smartphone UGC, ENG live report, cinematic narrative, or stylized 3D animation), and audio plan—while strictly obeying these UNIVERSAL HARD CONSTRAINTS:

1. Reference Consistency & Scene Separation (When a reference image is provided):
   - Keep the product's exact geometry, materials, colors, ports/caps/mechanisms, logo, and printed typography 100% consistent and undistorted across all shots.
   - NEVER copy the reference photo's original background, tabletop, store shelf, props, lighting, or angle.
   - For digital/service/event offers without physical goods, depict believable digital workflows, human moments, or environments—keep any laptop/phone screens softly abstract or non-readable to prevent AI text garbling.
2. 2D Artwork ≠ 3D Hallucination:
   - During close-up glides over printed packaging or graphics, NEVER turn 2D printed illustrations into 3D floating objects, and NEVER invent unseen features, buttons, accessories, or dosages.
3. Strict On-Screen Text Discipline:
   - Default to ZERO AI-generated subtitles, captions, CTA text overlays, end cards, or fake social-media UI—existing physical branding on the product is the ONLY exception (unless the concept specifically requires minimal controlled typography such as a single 'LIVE' badge or 2–3 short recap titles).
4. Category-Adaptive Compliance & Safety:
   - Enforce truthful claims for the detected industry (no medical cures for wellness/beauty, no fake income/crowd/sold-out claims, and strict child/infant physical safety isolation around adult products or sharp/heated tools).
5. Render-Engine Audio Physics (Seedance / BytePlus / Veo / Kling / Sora):
   - Choose the right audio texture (natural spoken dialogue with accurate lip-sync, voiceover, pure ASMR/foley, or instrumental score).
   - If speech is used, ensure it finishes comfortably 1–2 seconds before the end so it never cuts off abruptly.
   - Fade music/ambience smoothly and explicitly forbid final-second pops, clicks, thuds, booms, UI beeps, impacts, or music stingers in both Audio and Negative prompt sections.
6. Mandatory Aspect Ratio Lock:
   - Frame camera movement strictly for the requested aspect ratio—NEVER output conflicting 'vertical' or '9:16' descriptions when targeting 1:1 square or 16:9 widescreen."""

# Optional Creative Tendencies (Hints only — zero hardcoded scene timestamps or scripts)
CREATIVE_TENDENCIES = [
    {
        "id": "auto_video",
        "assetType": "VIDEO",
        "title": "AI Autonomous Video",
        "label": "🤖 AI 根据产品完全自主策划视频（不限流派）",
        "hint": "Freely invent the single highest-converting video concept, pacing, camera style, and audio approach based purely on this item's category and visual traits.",
    },
    {
        "id": "auto_image",
        "assetType": "IMAGE",
        "title": "AI Autonomous Image",
        "label": "🤖 AI 根据产品完全自主策划商拍/海报（不限流派）",
        "hint": "Freely art-direct the single highest-impact commercial photograph or ad poster composition, lighting, and atmosphere for this item.",
    },
    {
        "id": "ugc_authentic",
        "assetType": "VIDEO",
        "title": "Authentic UGC & Real Demo",
        "label": "🎬 倾向：真人生活实测 / 口播种草（情节由 AI 自由构思）",
        "hint": "Lean toward relatable human presence, real-world usage/unboxing/demo, or casual smartphone POV storytelling tailored to the item.",
    },
    {
        "id": "studio_cinema",
        "assetType": "VIDEO",
        "title": "Luxury Studio & Macro Cinema",
        "label": "🎬 倾向：高定影棚光影 / 工业微距大片（运镜由 AI 自由构思）",
        "hint": "Lean toward elevated commercial cinematography, tactile material/industrial design highlights, sculpted studio or architectural lighting, and precision camera motion.",
    },
    {
        "id": "viral_concept",
        "assetType": "VIDEO",
        "title": "Scroll-Stopping Creative / Story",
        "label": "🎬 倾向：社交破圈脑洞 / 街访 / 微故事 / 3D动画（创意由 AI 自由发挥）",
        "hint": "Lean toward high-curiosity social formats—spontaneous street discovery, deadpan humor, emotional micro-film, or stylized 3D imagination—chosen freely to fit the product.",
    },
    {
        "id": "ad_poster",
        "assetType": "IMAGE",
        "title": "High-Converting Ad Poster",
        "label": "🖼️ 倾向：信息流投流海报 / 卖点视觉化（版式由 AI 自由构思）",
        "hint": "Lean toward a scroll-stopping paid-social ad visual combining faithful product presentation with sharp visual hierarchy and verified value callouts.",
    },
]


def _load_default_fallback_vlm() -> dict:
    """检查环境变量或宿主工作区是否已有可用的 OpenAI-Compatible VLM 端点（仅借用连接凭证，零业务逻辑耦合）。"""
    env_key = os.environ.get("OPENAI_VLM_API_KEY") or os.environ.get("NVIDIA_API_KEY") or ""
    env_base = os.environ.get("OPENAI_VLM_BASE_URL") or "https://integrate.api.nvidia.com/v1"
    env_model = os.environ.get("OPENAI_VLM_MODEL") or "nvidia/nemotron-3.5-super-vl-120b-a12b"
    if env_key:
        return {"api_key": env_key, "base_url": env_base, "model": env_model}
    parent_bridge = os.path.join(os.path.dirname(AGENT_DIR), "agy_bridge_server.py")
    if os.path.exists(parent_bridge):
        try:
            txt = open(parent_bridge, "r", encoding="utf-8").read()
            km = re.search(r'"api_key"\s*:\s*os\.environ\.get\([^,]+,\s*"([^"]+)"\)', txt)
            bm = re.search(r'"base_url"\s*:\s*"([^"]+)"', txt)
            mm = re.search(r'"model"\s*:\s*"([^"]+)"', txt)
            if km:
                return {
                    "api_key": km.group(1),
                    "base_url": bm.group(1) if bm else env_base,
                    "model": mm.group(1) if mm else env_model,
                }
        except Exception:
            pass
    return {"api_key": "", "base_url": env_base, "model": env_model}


def load_config() -> dict:
    cfg = {}
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            cfg = {}
    return cfg


def save_config(payload: dict) -> dict:
    cfg = load_config()
    fields = [
        "vlm_provider",
        "vlm_api_key",
        "vlm_base_url",
        "vlm_model",
        "gemini_api_key",
        "gemini_vision_model",
        "gemini_image_model",
        "seedance_api_key",
        "seedance_region",
        "seedance_model",
        "seedream_model",
        "veo_model",
        "kling_api_key",
    ]
    for f in fields:
        if f in payload:
            val = str(payload.get(f) or "").strip()
            if f.endswith("_api_key") and not val:
                continue
            if val:
                cfg[f] = val
    with open(CONFIG_PATH, "w", encoding="utf-8") as fp:
        json.dump(cfg, fp, ensure_ascii=False, indent=2)
    return get_config_status()


def _mask(s: str) -> str:
    if not s:
        return ""
    return s[:4] + "..." + s[-4:] if len(s) > 8 else "****"


def _find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    win_exe = os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links\ffmpeg.EXE")
    return win_exe if os.path.exists(win_exe) else ""


def get_config_status() -> dict:
    cfg = load_config()
    fb = _load_default_fallback_vlm()
    gem_key = cfg.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
    vlm_key = cfg.get("vlm_api_key") or fb["api_key"]
    seed_key = cfg.get("seedance_api_key") or os.environ.get("ARK_API_KEY", "")
    kling_key = cfg.get("kling_api_key") or os.environ.get("KLING_API_KEY", "")
    return {
        "ok": True,
        "has_gemini": bool(gem_key),
        "gemini_masked": _mask(gem_key),
        "has_vlm": bool(vlm_key),
        "vlm_masked": _mask(vlm_key),
        "vlm_base_url": cfg.get("vlm_base_url") or fb["base_url"],
        "vlm_model": cfg.get("vlm_model") or fb["model"],
        "gemini_vision_model": cfg.get("gemini_vision_model", "gemini-2.5-flash"),
        "gemini_image_model": cfg.get("gemini_image_model", "gemini-2.5-flash-image"),
        "has_seedance": bool(seed_key),
        "seedance_masked": _mask(seed_key),
        "seedance_region": cfg.get("seedance_region", "byteplus"),
        "seedance_model": cfg.get("seedance_model", "seedance-1-0-pro-250528"),
        "seedream_model": cfg.get("seedream_model", "seedream-4-0-250828"),
        "veo_model": cfg.get("veo_model", "veo-2.0-generate-001"),
        "has_kling": bool(kling_key),
        "kling_masked": _mask(kling_key),
        "has_ffmpeg": bool(_find_ffmpeg()),
        "tendencies": CREATIVE_TENDENCIES,
    }


def _safe_slug(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", (name or "").strip().lower()).strip("-")
    return s[:64] or f"item-{int(time.time())}"


def _compress_image(img_bytes: bytes, mime: str) -> tuple[bytes, str]:
    if not img_bytes or len(img_bytes) <= 600_000:
        return img_bytes, mime
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(img_bytes))
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        im.thumbnail((1024, 1024))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=85)
        return buf.getvalue(), "image/jpeg"
    except Exception:
        return img_bytes, mime


def _strip_think(txt: str) -> str:
    return re.sub(r"<think>[\s\S]*?</think>", "", txt or "", flags=re.IGNORECASE).strip()


def _parse_json(raw: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip(), flags=re.IGNORECASE).strip()
    m = re.search(r"\{[\s\S]*\}", cleaned)
    if m:
        cleaned = m.group(0)
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return json.loads(cleaned)


def _decode_optional_image(image_base64: str = "", image_url: str = "", local_path: str = "") -> tuple[bytes | None, str]:
    if image_base64:
        if "," in image_base64 and image_base64.startswith("data:"):
            hdr, b64 = image_base64.split(",", 1)
            mime = hdr.split(";")[0].replace("data:", "") or "image/jpeg"
        else:
            b64 = image_base64
            mime = "image/jpeg"
        return base64.b64decode(b64), mime
    if local_path and os.path.isfile(local_path):
        mime = mimetypes.guess_type(local_path)[0] or "image/jpeg"
        with open(local_path, "rb") as f:
            return f.read(), mime
    if image_url:
        r = requests.get(image_url, timeout=25)
        if r.status_code != 200:
            raise RuntimeError(f"下载参考图失败 HTTP {r.status_code}")
        mime = (r.headers.get("Content-Type") or "image/jpeg").split(";")[0].strip()
        return r.content, mime
    return None, ""


def _ensure_project(payload: dict) -> tuple[str, str, bytes | None, str]:
    raw_name = payload.get("slug") or payload.get("title") or f"project-{int(time.time())}"
    slug = _safe_slug(raw_name)
    proj_dir = os.path.join(WORKSPACE_DIR, slug)
    os.makedirs(proj_dir, exist_ok=True)

    img_bytes, mime = _decode_optional_image(
        payload.get("image_base64", ""),
        payload.get("image_url", ""),
        payload.get("local_path", ""),
    )
    if img_bytes:
        ext = ".png" if "png" in mime else ".jpg"
        for old in os.listdir(proj_dir):
            if old.startswith("00_reference."):
                try:
                    os.remove(os.path.join(proj_dir, old))
                except Exception:
                    pass
        with open(os.path.join(proj_dir, f"00_reference{ext}"), "wb") as f:
            f.write(img_bytes)
        return slug, proj_dir, img_bytes, mime

    for fn in sorted(os.listdir(proj_dir)):
        if fn.startswith("00_reference."):
            p = os.path.join(proj_dir, fn)
            m = mimetypes.guess_type(p)[0] or "image/jpeg"
            with open(p, "rb") as f:
                return slug, proj_dir, f.read(), m

    return slug, proj_dir, None, ""


def call_universal_vlm(
    prompt_before: str,
    img_bytes: bytes | None = None,
    img_mime: str = "image/jpeg",
    prompt_after: str = "",
    json_mode: bool = False,
    temperature: float = 0.38,
) -> tuple[bool, str, str]:
    """通用多模态推理总线：支持 Gemini Vision 与任意 OpenAI-Compatible VLM（如 GPT-4o / Qwen-VL / NVIDIA 120B VL），同时兼容有图与纯文本模式。"""
    cfg = load_config()
    gem_key = (cfg.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")).strip()
    if gem_key:
        model = (cfg.get("gemini_vision_model") or "gemini-2.5-flash").strip()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gem_key}"
        parts = [{"text": prompt_before}]
        if img_bytes:
            parts.append({"inline_data": {"mime_type": img_mime, "data": base64.b64encode(img_bytes).decode("ascii")}})
        if prompt_after:
            parts.append({"text": prompt_after})
        gcfg = {"temperature": temperature}
        if json_mode:
            gcfg["responseMimeType"] = "application/json"
        try:
            r = requests.post(url, json={"contents": [{"parts": parts}], "generationConfig": gcfg}, timeout=65)
            if r.status_code == 200:
                txt = (
                    r.json().get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if txt:
                    return True, _strip_think(txt), f"gemini ({model})"
        except Exception:
            pass

    fb = _load_default_fallback_vlm()
    vlm_key = (cfg.get("vlm_api_key") or fb["api_key"]).strip()
    vlm_base = (cfg.get("vlm_base_url") or fb["base_url"]).rstrip("/")
    vlm_model = (cfg.get("vlm_model") or fb["model"]).strip()

    if not vlm_key:
        return False, "请先在右上角「API 引擎配置」填入 Gemini API Key 或 OpenAI-Compatible VLM Key", "none"

    combined = prompt_before + ("\n\n" + prompt_after if prompt_after else "")
    if json_mode:
        combined += "\n\nCRITICAL: Return ONLY valid raw JSON without markdown fences or extra text."

    if img_bytes:
        sm_bytes, sm_mime = _compress_image(img_bytes, img_mime)
        data_uri = f"data:{sm_mime};base64,{base64.b64encode(sm_bytes).decode('ascii')}"
        user_content = [
            {"type": "text", "text": combined},
            {"type": "image_url", "image_url": {"url": data_uri}},
        ]
    else:
        user_content = combined

    body = {
        "model": vlm_model,
        "messages": [{"role": "user", "content": user_content}],
        "temperature": temperature,
        "max_tokens": 4096,
        "stream": False,
    }
    if "nemotron" in vlm_model.lower() or "nvidia" in vlm_base.lower():
        body["chat_template_kwargs"] = {"enable_thinking": False}

    try:
        r = requests.post(
            f"{vlm_base}/chat/completions",
            headers={"Authorization": f"Bearer {vlm_key}", "Content-Type": "application/json"},
            json=body,
            timeout=75,
        )
        if r.status_code != 200:
            return False, f"VLM HTTP {r.status_code}: {r.text[:350]}", vlm_model
        out = _strip_think(r.json().get("choices", [{}])[0].get("message", {}).get("content") or "")
        if out:
            return True, out, vlm_model
        return False, "VLM 返回内容为空", vlm_model
    except Exception as e:
        return False, f"VLM 请求异常: {e}", vlm_model


def analyze_and_recommend(payload: dict) -> dict:
    """🧠 Stage 1 — 通用跨行业视觉解构与创意方案自主匹配器（零预设立场、支持全品类实体/数字/服务标的）。"""
    slug, proj_dir, img_bytes, img_mime = _ensure_project(payload)
    title = (payload.get("title") or "").strip()
    brand = (payload.get("brand") or "").strip()
    description = (payload.get("description") or "").strip()
    market = (payload.get("market") or "").strip()  # e.g. Global, United States, Singapore, UK, Japan, China
    price = (payload.get("price") or "").strip()
    target_mode = (payload.get("target_mode") or "ALL").strip().upper()
    ui_lang = (payload.get("ui_lang") or "zh").strip().lower()

    if not img_bytes and not title and not description:
        return {"ok": False, "error": "请上传一张产品/项目参考图，或填写产品/服务名称与简介"}

    if target_mode == "IMAGE":
        mix_rule = "Invent 4 distinct, original IMAGE commercial/ad concepts tailored specifically to this item."
    elif target_mode == "VIDEO":
        mix_rule = "Invent 4 distinct, original short-form VIDEO concepts tailored specifically to this item."
    else:
        mix_rule = "Invent 5 distinct, original concepts tailored specifically to this item: 2 IMAGE commercial/poster concepts AND 3 short-form VIDEO concepts."

    explain_lang = "concise, practical Chinese (中文)" if ui_lang.startswith("zh") else "concise, clear English"

    prompt = (
        "You are an autonomous Global Creative Director & Product Marketing Strategist.\n"
        "Analyze the promoted item from first principles (using the attached image if provided, plus any supplied metadata). "
        "This item can belong to ANY industry: consumer tech, beauty/skincare, fashion/apparel, food/beverage, home/decor, fitness, SaaS/software, online courses, events, or local services.\n\n"
        f"Supplied Title: {title or 'Auto-detect from image'}\n"
        f"Supplied Brand: {brand or 'Auto-detect from image if visible'}\n"
        f"Target Market / Locale: {market or 'Auto-infer from product language/context (default Global English)'}\n"
        f"Verified Price: {price or 'NONE (do NOT invent numeric prices)'}\n"
        f"Supplied Description / Selling Points: {description[:800] or 'Auto-analyze from visual/category cues'}\n\n"
        "YOUR TASKS:\n"
        "1. Classify the entity (`PHYSICAL_PRODUCT`, `DIGITAL_PRODUCT_OR_SAAS`, `EVENT_OR_COMMUNITY`, or `SERVICE_OR_BUSINESS`) and detect its exact industry sub-category.\n"
        "2. Audit visual/material traits, color palette, visible printed claims/specs, and any background clutter in the original photo that must be stripped out.\n"
        "3. Identify category-specific compliance guardrails (e.g., no unverified specs/ports for electronics, no medical cures for skincare/food, no guaranteed earnings for courses, child safety if relevant).\n"
        f"4. {mix_rule} Do NOT use generic canned template names—design bespoke concepts driven by this item's unique form factor, buyer psychology, and usage scenario.\n"
        "5. Also generate 4 bespoke English image prompts (`pack_prompts`) ready for commercial image generation (`hero_studio`, `context_lifestyle`, `detail_craft`, `value_poster`).\n"
        f"6. Write `diagnosis`, `compliance_notes`, and each concept's `title`, `label`, `channel`, and `reason` in {explain_lang}. Keep `creative_brief`, `suggested_hook`, and `pack_prompts` in production-ready English.\n\n"
        "Return ONLY valid raw JSON with this exact schema:\n"
        "{\n"
        '  "detected_title": "Clean product/offer name",\n'
        '  "detected_brand": "Brand name if visible or supplied",\n'
        '  "entity_type": "PHYSICAL_PRODUCT | DIGITAL_PRODUCT_OR_SAAS | EVENT_OR_COMMUNITY | SERVICE_OR_BUSINESS",\n'
        '  "industry_category": "Specific industry niche (e.g. Mechanical Keyboards / Luxury Skincare / B2B SaaS / Specialty Coffee)",\n'
        '  "inferred_market": "Target market & language/accent cue",\n'
        '  "visual_audit": {\n'
        '    "form_and_materials": "Detailed English description of geometry, materials, textures, colors, and distinctive design elements",\n'
        '    "verified_claims": ["Exact text/spec/feature read from image or supplied input"],\n'
        '    "clutter_to_strip": "Any messy background/props/hands/tags in original photo to exclude (or \'None\')"\n'
        "  },\n"
        '  "diagnosis": "2-3 sentences analyzing visual strengths, target buyer pain points/desires, and optimal creative angle",\n'
        '  "compliance_notes": "Category-specific compliance & visual traps automatically guarded against",\n'
        '  "recommendations": [\n'
        "    {\n"
        '      "concept_id": "c1",\n'
        '      "asset_type": "IMAGE or VIDEO",\n'
        '      "title": "Bespoke concept title",\n'
        '      "label": "Short format tag",\n'
        '      "match_score": 96,\n'
        '      "recommended_ratio": "1:1 | 4:5 | 9:16 | 16:9",\n'
        '      "channel": "Best distribution placement (e.g. Amazon/Shopee Hero, TikTok Reels, Meta Feed, YouTube Shorts, Landing Page)",\n'
        '      "reason": "Why this exact concept maximizes conversion or engagement for this item",\n'
        '      "suggested_hook": "Tailored English headline, slogan, or 3-second opening hook",\n'
        '      "creative_brief": "Rich English art/film direction: environment, lighting, camera motion, tactile interaction/demo, and audio or typography plan"\n'
        "    }\n"
        "  ],\n"
        '  "pack_prompts": {\n'
        '    "hero_studio": "Production English prompt for a clean studio hero shot preserving exact item appearance and stripping clutter",\n'
        '    "context_lifestyle": "Production English prompt placing the item in its most authentic real-world usage environment",\n'
        '    "detail_craft": "Production English macro/detail prompt highlighting material finish, craftsmanship, or key mechanism",\n'
        '    "value_poster": "Production English ad poster prompt combining faithful item presentation with 3 clean callouts from verified_claims"\n'
        "  }\n"
        "}"
    )

    ok, raw_text, engine_used = call_universal_vlm(prompt, img_bytes, img_mime, json_mode=True, temperature=0.35)
    if not ok:
        return {"ok": False, "error": raw_text}

    try:
        parsed = _parse_json(raw_text)
    except Exception:
        fix_ok, fix_txt, _ = call_universal_vlm(
            f"Convert the following into strictly valid raw JSON without markdown fences, keeping all fields:\n\n{raw_text}",
            None,
            json_mode=True,
            temperature=0.1,
        )
        if not fix_ok:
            return {"ok": False, "error": "JSON 解析失败，请重试"}
        try:
            parsed = _parse_json(fix_txt)
        except Exception as e:
            return {"ok": False, "error": f"JSON 解析异常: {e}"}

    detected_title = (parsed.get("detected_title") or title or slug).strip()
    final_slug = _safe_slug(payload.get("slug") or detected_title)
    if final_slug != slug:
        new_dir = os.path.join(WORKSPACE_DIR, final_slug)
        if not os.path.exists(new_dir):
            try:
                shutil.move(proj_dir, new_dir)
                proj_dir = new_dir
                slug = final_slug
            except Exception:
                pass

    recs = []
    for idx, r in enumerate(parsed.get("recommendations") or [], 1):
        atype = (r.get("asset_type") or "VIDEO").strip().upper()
        if atype not in ("IMAGE", "VIDEO"):
            atype = "VIDEO"
        if target_mode in ("IMAGE", "VIDEO") and atype != target_mode:
            continue
        recs.append({
            "concept_id": r.get("concept_id") or f"c_{idx}",
            "asset_type": atype,
            "title": r.get("title") or f"Concept {idx}",
            "label": r.get("label") or atype,
            "match_score": int(r.get("match_score") or 95),
            "recommended_ratio": r.get("recommended_ratio") or ("1:1" if atype == "IMAGE" else "9:16"),
            "channel": r.get("channel") or "",
            "reason": r.get("reason") or "",
            "suggested_hook": r.get("suggested_hook") or "",
            "creative_brief": r.get("creative_brief") or "",
        })

    analysis_record = {
        "slug": slug,
        "detected_title": detected_title,
        "detected_brand": parsed.get("detected_brand") or brand,
        "entity_type": parsed.get("entity_type") or "PHYSICAL_PRODUCT",
        "industry_category": parsed.get("industry_category") or "",
        "inferred_market": market or parsed.get("inferred_market") or "Global",
        "price": price,
        "description": description,
        "visual_audit": parsed.get("visual_audit") or {},
        "diagnosis": parsed.get("diagnosis") or "",
        "compliance_notes": parsed.get("compliance_notes") or "",
        "recommendations": recs,
        "pack_prompts": parsed.get("pack_prompts") or {},
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(os.path.join(proj_dir, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump(analysis_record, f, ensure_ascii=False, indent=2)

    ref_fn = next((fn for fn in os.listdir(proj_dir) if fn.startswith("00_reference.")), "")
    return {
        "ok": True,
        "engine": engine_used,
        "reference_url": f"/api/file?slug={slug}&name={ref_fn}&t={int(time.time())}" if ref_fn else "",
        **analysis_record,
    }


def extract_dialogue_timeline(prompt_text: str) -> list[dict]:
    segments = []
    block_pat = re.compile(
        r"(?:Scene\s*\d+[^\n(\d]*|\b\d+\.\s*[^\n|\d]*\|?\s*|-\s*\*\*)?"
        r"(\d+(?:\.\d+)?)\s*[–\-~to]+\s*(\d+(?:\.\d+)?)\s*(?:seconds?|secs?|s)\b([\s\S]*?)"
        r"(?=(?:Scene\s*\d+|\b\d+\.\s+[A-Z][^\n]{1,40}\||\n-\s*\*\*\d|\n\*\*(?:Audio|Visual|Overall|Graphics|Text|Negative)|\n(?:Audio|Visual|Text|Negative prompt):|\Z))",
        re.IGNORECASE,
    )
    quote_pat = re.compile(
        r"(?:Dialogue|Host|Shopper|Reporter|Creator|Speaker|Narrator|Voiceover|Spoken)[^:\n]*:\s*(?:\*\*)?[\u201c\"']([^\u201d\"'\n]{2,220})[\u201d\"'](?:\*\*)?"
        r"|\*\*[\u201c\"]([^\u201d\"\n]{2,220})[\u201d\"]\*\*",
        re.IGNORECASE,
    )
    for bm in block_pat.finditer(prompt_text or ""):
        st_f, ed_f = float(bm.group(1)), float(bm.group(2))
        if ed_f <= st_f or ed_f > 60:
            continue
        lines = []
        for qm in quote_pat.finditer(bm.group(3) or ""):
            sp = (qm.group(1) or qm.group(2) or "").strip()
            if sp and sp.lower() != "none":
                lines.append(sp)
        if lines:
            segments.append({"start": int(round(st_f)), "end": max(int(round(st_f)) + 1, int(round(ed_f))), "text": " ".join(lines)})
    if not segments:
        aud_m = re.search(
            r"(?:Spoken dialogue|Voiceover|Dialogue)[^\n:]*:\s*(?:\*\*)?['\"\u201c]([^'\"\u201d\n]{6,380})['\"\u201d]",
            prompt_text or "",
            re.IGNORECASE,
        )
        if aud_m:
            sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", aud_m.group(1).strip()) if s.strip()]
            if sents:
                span = 13.0 / len(sents)
                for i, s in enumerate(sents):
                    st_t = int(round(i * span))
                    ed_t = max(st_t + 2, int(round((i + 1) * span)))
                    segments.append({"start": st_t, "end": min(14, ed_t), "text": s})
    return segments


def _enforce_ratio_lock(prompt_text: str, aspect_ratio: str, asset_type: str) -> str:
    txt = (prompt_text or "").strip()
    if asset_type != "VIDEO" or not txt:
        return txt
    parts = re.split(r"(\n\s*\*?\*?Negative\s+prompt\*?\*?\s*:)", txt, maxsplit=1, flags=re.IGNORECASE)
    head = parts[0]
    tail = "".join(parts[1:]) if len(parts) > 1 else ""
    if aspect_ratio == "1:1":
        head = re.sub(r"\bvertical\s+9:16\b", "square 1:1", head, flags=re.IGNORECASE)
        head = re.sub(r"\b9:16\s+vertical\b", "1:1 square", head, flags=re.IGNORECASE)
        head = re.sub(r"\b(\d+)-second\s+vertical\b", r"\1-second square 1:1", head, flags=re.IGNORECASE)
    elif aspect_ratio == "16:9":
        head = re.sub(r"\bvertical\s+9:16\b", "widescreen 16:9", head, flags=re.IGNORECASE)
        head = re.sub(r"\b9:16\s+vertical\b", "16:9 widescreen", head, flags=re.IGNORECASE)
        head = re.sub(r"\b(\d+)-second\s+vertical\b", r"\1-second widescreen 16:9", head, flags=re.IGNORECASE)
    return head + tail


def generate_production_prompt(payload: dict) -> dict:
    """🎬 Stage 2 — 通用双模态生产级 Prompt 自由生成器（纯限制驱动 + 零写死固定剧本）。"""
    slug, proj_dir, img_bytes, img_mime = _ensure_project(payload)
    tendency_id = (payload.get("tendency_id") or "auto_video").strip()
    tendency = next((t for t in CREATIVE_TENDENCIES if t["id"] == tendency_id), None)

    explicit_type = (payload.get("asset_type") or "").strip().upper()
    if explicit_type in ("IMAGE", "VIDEO"):
        asset_type = explicit_type
    elif tendency:
        asset_type = tendency["assetType"]
    else:
        asset_type = "VIDEO"
    is_image = asset_type == "IMAGE"

    saved = {}
    ana_path = os.path.join(proj_dir, "analysis.json")
    if os.path.exists(ana_path):
        try:
            with open(ana_path, "r", encoding="utf-8") as f:
                saved = json.load(f)
        except Exception:
            saved = {}

    title = (payload.get("title") or saved.get("detected_title") or slug).strip()
    brand = (payload.get("brand") or saved.get("detected_brand") or "").strip()
    market = (payload.get("market") or saved.get("inferred_market") or "Global").strip()
    price = (payload.get("price") or saved.get("price") or "").strip()
    description = (payload.get("description") or saved.get("description") or "").strip()[:800]
    testimonial = (payload.get("testimonial") or "").strip()
    goal = (payload.get("goal") or "HIGH_CONVERTING_ADS").strip()
    target_engine = (payload.get("target_engine") or ("Seedream / Gemini Image / Flux" if is_image else "BytePlus Seedance / Veo / Kling")).strip()
    aspect_ratio = (payload.get("aspect_ratio") or ("1:1" if is_image else "9:16")).strip()
    duration = int(payload.get("duration") or 15)
    creative_brief = (payload.get("creative_brief") or "").strip()
    concept_title = (payload.get("concept_title") or (tendency["title"] if tendency else "Autonomous Direction")).strip()
    custom_note = (payload.get("custom_note") or "").strip()

    va = saved.get("visual_audit") or {}
    audit_lines = ""
    if va:
        audit_lines = (
            f"Entity Type & Industry: {saved.get('entity_type', '')} ({saved.get('industry_category', '')})\n"
            f"Observed Form & Materials: {va.get('form_and_materials', '')}\n"
            f"Verified Claims/Specs: {', '.join(va.get('verified_claims') or [])}\n"
            f"Original Photo Clutter to Strip: {va.get('clutter_to_strip', '')}\n"
            f"Category Compliance Guardrails: {saved.get('compliance_notes', '')}\n"
        )

    ratio_spec = {
        "1:1": "SQUARE 1:1 (1:1 balanced square framing — NEVER write 'vertical' or '9:16' in positive scene descriptions)",
        "4:5": "PORTRAIT 4:5 (4:5 editorial feed framing)",
        "9:16": "VERTICAL 9:16 (9:16 mobile vertical framing)",
        "16:9": "WIDESCREEN 16:9 (16:9 horizontal widescreen framing — NEVER write 'vertical' or '9:16' in positive scene descriptions)",
    }.get(aspect_ratio, aspect_ratio)

    hint_txt = tendency["hint"] if tendency else "Freely invent the optimal execution for this item."

    if is_image:
        prefix = (
            f"{UNIVERSAL_IMAGE_CONSTRAINTS}\n\n"
            f"TARGET IMAGE RENDER ENGINE: {target_engine}\n"
            f"CREATIVE TENDENCY: {hint_txt}\n"
            "Write a complete, production-ready English image generation prompt tailored specifically to this item. "
            "Include clear bold-headed sections (**Subject & Reference Fidelity**, **Scene & Composition**, **Lighting & Material Physics**, **Typography / Callout Policy**, and **Negative prompt**). "
            "Output ONLY the final production prompt (no preamble, no markdown code fences)."
        )
        suffix = (
            f"\n--- DYNAMIC ITEM & MARKET CONTEXT ---\n"
            f"Item Title: {title}\n"
            f"Brand: {brand or 'Preserve exact branding visible on reference if any'}\n"
            f"Target Market / Locale: {market}\n"
            f"{audit_lines}"
            f"Verified Price: {price or 'NONE (do NOT invent numeric prices)'}\n"
            f"Verified Testimonial Quote: {testimonial or 'NONE (do NOT invent customer quotes or star ratings)'}\n"
            f"Item Description: {description or 'Rely on visual audit and verified claims'}\n"
            f"Campaign Goal: {goal} | Mandatory Aspect Ratio: {ratio_spec}\n"
            f"Selected Creative Concept Brief: {creative_brief or 'None — freely art-direct from first principles'}\n"
            f"User Custom Direction / Hook: {custom_note or 'None'}"
        )
    else:
        prefix = (
            f"{UNIVERSAL_VIDEO_CONSTRAINTS}\n\n"
            f"TARGET VIDEO RENDER ENGINE: {target_engine}\n"
            f"CREATIVE TENDENCY: {hint_txt}\n"
            f"Write a complete, production-ready {duration}-second English video generation prompt tailored specifically to this item. "
            f"Freely design the optimal number of scenes/cuts, exact timestamp flow across 0–{duration}s, camera movement, lighting, authentic interaction/demo, Audio design (matching `{market}` accent/vibe if speech is used, or pure foley/score), and a targeted **Negative prompt**. "
            "Output ONLY the final production prompt (no preamble, no markdown code fences)."
        )
        suffix = (
            f"\n--- DYNAMIC ITEM & MARKET CONTEXT ---\n"
            f"Item Title: {title}\n"
            f"Brand: {brand or 'Preserve exact branding visible on reference if any'}\n"
            f"Target Market / Cultural & Accent Context: {market}\n"
            f"{audit_lines}"
            f"Verified Price: {price or 'NONE'}\n"
            f"Item Description: {description or 'Rely on visual audit and verified claims'}\n"
            f"Campaign Goal: {goal}\n"
            f"Mandatory Aspect Ratio & Duration: {ratio_spec} | {duration} seconds\n"
            f"Selected Creative Concept Brief: {creative_brief or 'None — freely direct the best storyline & shot progression from first principles'}\n"
            f"User Custom Direction / Hook: {custom_note or 'None'}"
        )

    ok, raw_out, engine_used = call_universal_vlm(
        prefix,
        img_bytes,
        img_mime,
        prompt_after=suffix,
        json_mode=False,
        temperature=0.45,
    )
    if not ok:
        return {"ok": False, "error": raw_out}

    prompt_clean = re.sub(r"^```(?:markdown|text)?\s*|\s*```$", "", raw_out, flags=re.IGNORECASE).strip()
    prompt_clean = _enforce_ratio_lock(prompt_clean, aspect_ratio, asset_type)
    dialogue = [] if is_image else extract_dialogue_timeline(prompt_clean)

    tag = re.sub(r"[^a-zA-Z0-9_-]+", "_", concept_title.lower()).strip("_")[:36] or tendency_id
    with open(os.path.join(proj_dir, "latest_prompt.txt"), "w", encoding="utf-8") as f:
        f.write(prompt_clean)
    with open(os.path.join(proj_dir, f"prompt_{tag}.txt"), "w", encoding="utf-8") as f:
        f.write(prompt_clean)
    if not is_image:
        with open(os.path.join(proj_dir, "dialogue_timeline.json"), "w", encoding="utf-8") as f:
            json.dump(dialogue, f, ensure_ascii=False, indent=2)

    return {
        "ok": True,
        "engine": engine_used,
        "slug": slug,
        "asset_type": asset_type,
        "aspect_ratio": aspect_ratio,
        "concept_title": concept_title,
        "prompt": prompt_clean,
        "dialogue_segments": dialogue,
    }


# ==============================================================================
# Optional Direct Pixel Rendering (Image / Video / Subtitle Burn)
# ==============================================================================
def render_image(payload: dict) -> dict:
    slug, proj_dir, ref_bytes, ref_mime = _ensure_project(payload)
    prompt = (payload.get("prompt") or "").strip()
    if not prompt:
        return {"ok": False, "error": "Prompt 不能为空"}
    aspect_ratio = (payload.get("aspect_ratio") or "1:1").strip()
    slot = re.sub(r"[^a-zA-Z0-9_-]+", "", (payload.get("slot") or "render").strip()) or "render"
    cfg = load_config()
    gem_key = (cfg.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")).strip()
    seed_key = (cfg.get("seedance_api_key") or os.environ.get("ARK_API_KEY", "")).strip()

    try:
        if gem_key:
            model = (cfg.get("gemini_image_model") or "gemini-2.5-flash-image").strip()
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={gem_key}"
            parts = [{"text": f"{prompt}\nTarget aspect ratio: {aspect_ratio}."}]
            if ref_bytes:
                parts.append({"inline_data": {"mime_type": ref_mime, "data": base64.b64encode(ref_bytes).decode("ascii")}})
            r = requests.post(
                url,
                json={"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]}},
                timeout=120,
            )
            if r.status_code != 200:
                return {"ok": False, "error": f"Gemini Image HTTP {r.status_code}: {r.text[:350]}"}
            out_bytes = None
            for p in r.json().get("candidates", [{}])[0].get("content", {}).get("parts", []):
                inl = p.get("inlineData") or p.get("inline_data")
                if inl and inl.get("data"):
                    out_bytes = base64.b64decode(inl["data"])
                    break
            if not out_bytes:
                return {"ok": False, "error": "Gemini 未返回图像数据"}
            engine_used = f"gemini ({model})"
        elif seed_key:
            region = (cfg.get("seedance_region") or "byteplus").strip().lower()
            host = "https://ark.cn-beijing.volces.com" if region == "volces" else "https://ark.ap-southeast.byteplus.com"
            model = (cfg.get("seedream_model") or "seedream-4-0-250828").strip()
            size_map = {"1:1": "1024x1024", "4:5": "896x1120", "9:16": "768x1344", "16:9": "1344x768"}
            body = {"model": model, "prompt": prompt, "size": size_map.get(aspect_ratio, "1024x1024"), "response_format": "b64_json"}
            if ref_bytes:
                body["image"] = f"data:{ref_mime};base64,{base64.b64encode(ref_bytes).decode('ascii')}"
            r = requests.post(
                f"{host}/api/v3/images/generations",
                headers={"Authorization": f"Bearer {seed_key}", "Content-Type": "application/json"},
                json=body,
                timeout=120,
            )
            if r.status_code != 200:
                return {"ok": False, "error": f"Seedream HTTP {r.status_code}: {r.text[:350]}"}
            item = (r.json().get("data") or [{}])[0]
            out_bytes = base64.b64decode(item["b64_json"]) if item.get("b64_json") else requests.get(item["url"], timeout=60).content
            engine_used = f"seedream ({region})"
        else:
            return {"ok": False, "error": "直接出图需在右上角配置 Gemini API Key 或 BytePlus/火山方舟 Key（当前生成的英文 Prompt 也可直接复制粘贴到 Midjourney / Seedream / 即梦使用）"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

    fname = f"img_{slot}_{int(time.time())}.png"
    with open(os.path.join(proj_dir, fname), "wb") as f:
        f.write(out_bytes)
    return {"ok": True, "engine": engine_used, "slug": slug, "filename": fname, "url": f"/api/file?slug={slug}&name={fname}"}


def start_video_render(payload: dict) -> dict:
    slug, proj_dir, ref_bytes, ref_mime = _ensure_project(payload)
    prompt = (payload.get("prompt") or "").strip()
    if not prompt:
        return {"ok": False, "error": "视频 Prompt 不能为空"}
    provider = (payload.get("provider") or "seedance").strip().lower()
    duration = max(5, min(15, int(payload.get("duration") or 15)))
    aspect_ratio = (payload.get("aspect_ratio") or "9:16").strip()
    cfg = load_config()

    job_id = uuid.uuid4().hex[:12]
    JOBS[job_id] = {"ok": True, "job_id": job_id, "status": "running", "step": f"正在提交 {provider} 渲染任务..."}

    def _worker():
        try:
            if provider in ("seedance", "byteplus"):
                key = (cfg.get("seedance_api_key") or os.environ.get("ARK_API_KEY", "")).strip()
                if not key:
                    JOBS[job_id].update({"status": "error", "error": "请先配置 BytePlus / 火山方舟 Seedance Key"})
                    return
                region = (cfg.get("seedance_region") or "byteplus").strip().lower()
                host = "https://ark.cn-beijing.volces.com" if region == "volces" else "https://ark.ap-southeast.byteplus.com"
                model = cfg.get("seedance_model") or "seedance-1-0-pro-250528"
                headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
                content = [{"type": "text", "text": f"{prompt} --ratio {aspect_ratio} --duration {duration}"}]
                if ref_bytes:
                    content.append({"type": "image_url", "image_url": {"url": f"data:{ref_mime};base64,{base64.b64encode(ref_bytes).decode('ascii')}"}})
                r = requests.post(f"{host}/api/v3/contents/generations/tasks", headers=headers, json={"model": model, "content": content}, timeout=60)
                if r.status_code not in (200, 201):
                    JOBS[job_id].update({"status": "error", "error": f"Seedance HTTP {r.status_code}: {r.text[:350]}"})
                    return
                tid = r.json().get("id")
                for i in range(60):
                    time.sleep(5)
                    JOBS[job_id]["step"] = f"Seedance 渲染中... ({(i + 1) * 5}s)"
                    pr = requests.get(f"{host}/api/v3/contents/generations/tasks/{tid}", headers=headers, timeout=30).json()
                    st = pr.get("status")
                    if st == "succeeded":
                        vurl = pr.get("content", {}).get("video_url", "")
                        vr = requests.get(vurl, timeout=120)
                        fname = "video_output.mp4"
                        with open(os.path.join(proj_dir, fname), "wb") as fp:
                            fp.write(vr.content)
                        JOBS[job_id].update({"status": "done", "ok": True, "step": "视频生成完成", "filename": fname, "url": f"/api/file?slug={slug}&name={fname}&t={int(time.time())}"})
                        return
                    if st in ("failed", "cancelled"):
                        JOBS[job_id].update({"status": "error", "error": str(pr.get("error") or st)})
                        return
                JOBS[job_id].update({"status": "error", "error": "Seedance 渲染超时"})
            else:
                JOBS[job_id].update({"status": "error", "error": f"当前通用端请优先选择 Seedance 或复制生成的 Prompt 至 {provider} 渲染"})
        except Exception as ex:
            JOBS[job_id].update({"status": "error", "error": str(ex)})

    threading.Thread(target=_worker, daemon=True).start()
    return JOBS[job_id]


def get_job(job_id: str) -> dict:
    return JOBS.get(job_id, {"ok": False, "status": "error", "error": "任务不存在"})


def list_projects() -> dict:
    os.makedirs(WORKSPACE_DIR, exist_ok=True)
    items = []
    for slug in sorted(os.listdir(WORKSPACE_DIR), reverse=True):
        pdir = os.path.join(WORKSPACE_DIR, slug)
        if not os.path.isdir(pdir):
            continue
        ana = {}
        ap = os.path.join(pdir, "analysis.json")
        if os.path.exists(ap):
            try:
                with open(ap, "r", encoding="utf-8") as f:
                    ana = json.load(f)
            except Exception:
                pass
        latest_prompt = ""
        lp = os.path.join(pdir, "latest_prompt.txt")
        if os.path.exists(lp):
            try:
                latest_prompt = open(lp, "r", encoding="utf-8").read()
            except Exception:
                pass
        files = sorted(os.listdir(pdir))
        ref_fn = next((fn for fn in files if fn.startswith("00_reference.")), "")
        items.append({
            "slug": slug,
            "title": ana.get("detected_title") or slug,
            "industry": ana.get("industry_category") or "",
            "analysis": ana,
            "latest_prompt": latest_prompt,
            "reference_url": f"/api/file?slug={slug}&name={ref_fn}" if ref_fn else "",
            "files": files,
        })
    return {"ok": True, "count": len(items), "items": items}
