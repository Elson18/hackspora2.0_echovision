import json
import logging
import httpx
from typing import Dict, Any, List, Optional
from core.config import settings

logger = logging.getLogger(__name__)

SUPPORTED_CATEGORIES = [
    "ROAD", "STREET_LIGHT", "GARBAGE", "DRAINAGE", "WATER_SUPPLY", 
    "ELECTRICITY", "TRAFFIC", "PUBLIC_SAFETY", "SANITATION", 
    "PARKS", "PUBLIC_PROPERTY", "OTHER"
]

SUPPORTED_PRIORITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

# Mapping of category to default department names as configured in seeder
CATEGORY_TO_DEPARTMENT = {
    "ROAD": "Road Maintenance",
    "STREET_LIGHT": "Electrical",
    "GARBAGE": "Waste Management",
    "DRAINAGE": "Drainage",
    "WATER_SUPPLY": "Water Supply",
    "ELECTRICITY": "Electrical",
    "TRAFFIC": "Traffic",
    "PUBLIC_SAFETY": "Public Safety",
    "SANITATION": "Sanitation",
    "PARKS": "Parks",
    "PUBLIC_PROPERTY": "Road Maintenance",
    "OTHER": "Sanitation"
}

class AIService:
    def __init__(self):
        self.api_key = settings.AI_API_KEY
        self.api_url = settings.AI_API_URL
        self.model = settings.AI_MODEL

    async def analyze_complaint(self, description: str) -> Dict[str, Any]:
        """
        Analyze a citizen complaint description and return structured assessment.
        Falls back to rule-based analysis if OpenAI API key is default/missing or fails.
        """
        if not self.api_key or self.api_key == "mock-key":
            logger.info("Using local rule-based fallback for complaint analysis.")
            return self._fallback_analyze(description)

        try:
            prompt = self._build_analysis_prompt(description)
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "You are a municipal citizen complaint assessment AI. Return ONLY a JSON object."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.1,
                    "response_format": {"type": "json_object"}
                }
                
                response = await client.post(
                    f"{self.api_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    result = json.loads(content)
                    validated_result = self._validate_and_sanitize_response(result, description)
                    if validated_result:
                        return validated_result
                
                logger.warning(f"AI API returned status {response.status_code}. Using fallback.")
        except Exception as e:
            logger.warning(f"Error calling AI completions API: {e}. Using fallback.")

        return self._fallback_analyze(description)

    def _build_analysis_prompt(self, description: str) -> str:
        return f"""
Analyze the following citizen complaint and return a JSON object with:
- "category": Must be exactly one of: {", ".join(SUPPORTED_CATEGORIES)}
- "subcategory": A specific subcategory string (e.g. "POTHOLE", "BURNT_BULB", "SEWAGE_LEAK")
- "severity": Must be exactly one of: {", ".join(SUPPORTED_PRIORITIES)}
- "department": The department handling this. One of: {", ".join(list(CATEGORY_TO_DEPARTMENT.values()))}
- "summary": A short, 1-sentence summarization of the issue.
- "keywords": A list of 3-5 relevant lowercase search keyword strings.

Complaint:
"{description}"

Response JSON format:
{{
  "category": "ROAD",
  "subcategory": "POTHOLE",
  "severity": "HIGH",
  "department": "Road Maintenance",
  "summary": "Example summary text...",
  "keywords": ["pothole", "road", "safety"]
}}
"""

    def _validate_and_sanitize_response(self, result: Dict[str, Any], description: str) -> Optional[Dict[str, Any]]:
        # Validate critical fields are present and matched against allowed categories/severities
        try:
            category = str(result.get("category", "")).upper().strip()
            if category not in SUPPORTED_CATEGORIES:
                category = "OTHER"
                
            severity = str(result.get("severity", "")).upper().strip()
            if severity not in SUPPORTED_PRIORITIES:
                severity = "MEDIUM"
                
            department = result.get("department", CATEGORY_TO_DEPARTMENT.get(category))
            if department not in CATEGORY_TO_DEPARTMENT.values():
                department = CATEGORY_TO_DEPARTMENT.get(category)
                
            return {
                "category": category,
                "subcategory": str(result.get("subcategory", "GENERAL")).upper(),
                "severity": severity,
                "department": department,
                "summary": str(result.get("summary", description[:100])),
                "keywords": [str(k).lower() for k in result.get("keywords", ["complaint"])]
            }
        except Exception:
            return None

    def _fallback_analyze(self, description: str) -> Dict[str, Any]:
        """
        Rule-based assessment algorithm mapping words to categories, severities, and departments.
        """
        desc_lower = description.lower()
        
        # Default fallback categorization
        category = "OTHER"
        subcategory = "GENERAL"
        severity = "MEDIUM"
        keywords = ["complaint"]
        
        # Rule checks
        if any(w in desc_lower for w in ["street light", "streetlight", "light bulb", "broken bulb", "lamp post"]):
            category = "STREET_LIGHT"
            subcategory = "BURNT_BULB" if "bulb" in desc_lower or "broken" in desc_lower else "NO_POWER"
            keywords.extend(["street light", "electrical"])
        elif any(w in desc_lower for w in ["pothole", "road", "street", "tar", "asphalt", "cracks"]):
            category = "ROAD"
            subcategory = "POTHOLE" if "pothole" in desc_lower else "ROAD_DAMAGE"
            keywords.extend(["road", "pavement"])
        elif any(w in desc_lower for w in ["light", "bulb", "dark", "lamp", "post"]):
            category = "STREET_LIGHT"
            subcategory = "BURNT_BULB" if "bulb" in desc_lower or "broken" in desc_lower else "NO_POWER"
            keywords.extend(["street light", "electrical"])
        elif any(w in desc_lower for w in ["garbage", "trash", "dump", "waste", "litter", "rubbish", "plastic"]):
            category = "GARBAGE"
            subcategory = "OVERFLOWING_BIN" if "bin" in desc_lower or "overflow" in desc_lower else "ILLEGAL_DUMPING"
            keywords.extend(["garbage", "sanitation", "waste"])
        elif any(w in desc_lower for w in ["drain", "sewer", "sewage", "gutter", "overflow", "manhole"]):
            category = "DRAINAGE"
            subcategory = "BLOCKAGE" if "block" in desc_lower or "clog" in desc_lower else "SEWER_OVERFLOW"
            keywords.extend(["drainage", "sewage"])
        elif any(w in desc_lower for w in ["water", "pipe", "leak", "tap", "supply", "drinking"]):
            category = "WATER_SUPPLY"
            subcategory = "PIPE_LEAK" if "leak" in desc_lower or "burst" in desc_lower else "NO_SUPPLY"
            keywords.extend(["water", "utility"])
        elif any(w in desc_lower for w in ["power", "electricity", "wire", "shock", "voltage", "cable"]):
            category = "ELECTRICITY"
            subcategory = "HANGING_WIRE" if "wire" in desc_lower or "hanging" in desc_lower else "POWER_OUTAGE"
            keywords.extend(["electricity", "power"])
        elif any(w in desc_lower for w in ["traffic", "signal", "jam", "vehicle", "parking", "crosswalk"]):
            category = "TRAFFIC"
            subcategory = "SIGNAL_FAULT" if "signal" in desc_lower or "light" in desc_lower else "CONGESTION"
            keywords.extend(["traffic", "vehicles"])
        elif any(w in desc_lower for w in ["police", "crime", "robbery", "theft", "safety", "threat", "harass", "accident"]):
            category = "PUBLIC_SAFETY"
            subcategory = "HAZARD" if "accident" in desc_lower or "hazard" in desc_lower else "CRIME"
            keywords.extend(["safety", "security"])
        elif any(w in desc_lower for w in ["clean", "hygiene", "toilet", "sanitation", "smell", "odor"]):
            category = "SANITATION"
            subcategory = "PUBLIC_TOILET" if "toilet" in desc_lower else "UNHYGIENIC"
            keywords.extend(["sanitation", "hygiene"])
        elif any(w in desc_lower for w in ["park", "tree", "garden", "bench", "grass", "playground"]):
            category = "PARKS"
            subcategory = "FALLEN_TREE" if "tree" in desc_lower or "fall" in desc_lower else "PARK_MAINTENANCE"
            keywords.extend(["park", "recreation"])
        elif any(w in desc_lower for w in ["government", "building", "statue", "wall", "fence", "facility"]):
            category = "PUBLIC_PROPERTY"
            subcategory = "VANDALISM" if "vandalism" in desc_lower or "paint" in desc_lower else "DAMAGE"
            keywords.extend(["public property"])

        # Determine severity
        if any(w in desc_lower for w in ["accident", "injured", "danger", "hazard", "shock", "live wire", "death", "die"]):
            severity = "CRITICAL"
        elif any(w in desc_lower for w in ["block", "overflow", "leak", "leakage", "broken", "dark", "night"]):
            severity = "HIGH"
        elif any(w in desc_lower for w in ["delay", "smell", "dirty", "litter"]):
            severity = "MEDIUM"
        else:
            severity = "LOW"

        department = CATEGORY_TO_DEPARTMENT.get(category, "Sanitation")
        summary = description[:80] + "..." if len(description) > 80 else description
        
        # Clean duplicates in keywords
        unique_keywords = list(dict.fromkeys(keywords))
        
        return {
            "category": category,
            "subcategory": subcategory,
            "severity": severity,
            "department": department,
            "summary": summary,
            "keywords": unique_keywords
        }

    async def detect_language(self, text: str) -> Dict[str, Any]:
        if not self.api_key or self.api_key == "mock-key":
            return self._fallback_detect_language(text)
            
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "You are a language detection AI. Return ONLY a JSON object."},
                        {"role": "user", "content": f"Identify the language of the following text. Respond with ONLY a JSON object containing 'detected_language' (as ISO 639-1 code like 'en', 'ta', 'hi', etc.) and 'confidence' (float). Text:\n{text}"}
                    ],
                    "temperature": 0.0,
                    "response_format": {"type": "json_object"}
                }
                response = await client.post(f"{self.api_url}/chat/completions", headers=headers, json=payload)
                if response.status_code == 200:
                    result = json.loads(response.json()["choices"][0]["message"]["content"])
                    return {
                        "detected_language": result.get("detected_language", "en"),
                        "confidence": float(result.get("confidence", 1.0))
                    }
        except Exception:
            pass
        return self._fallback_detect_language(text)

    async def translate_text(self, text: str, target_lang: str = "en") -> str:
        if not text:
            return ""
        if not self.api_key or self.api_key == "mock-key":
            return self._fallback_translate(text, target_lang)
            
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": "You are a professional translator. Respond with ONLY the translated text. Do not add any introduction, explanations, or quotes."},
                        {"role": "user", "content": f"Translate the following text into {target_lang}. Text:\n{text}"}
                    ],
                    "temperature": 0.1
                }
                response = await client.post(f"{self.api_url}/chat/completions", headers=headers, json=payload)
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            pass
        return self._fallback_translate(text, target_lang)

    def _fallback_detect_language(self, text: str) -> Dict[str, Any]:
        import re
        if re.search(r"[\u0b80-\u0bff]", text):
            return {"detected_language": "ta", "confidence": 0.98}
        if re.search(r"[\u0900-\u097f]", text):
            return {"detected_language": "hi", "confidence": 0.98}
        if re.search(r"[\u0c00-\u0c7f]", text):
            return {"detected_language": "te", "confidence": 0.98}
        if re.search(r"[\u0c80-\u0cff]", text):
            return {"detected_language": "kn", "confidence": 0.98}
        if re.search(r"[\u0d00-\u0d7f]", text):
            return {"detected_language": "ml", "confidence": 0.98}
        return {"detected_language": "en", "confidence": 1.0}

    def _fallback_translate(self, text: str, target_lang: str) -> str:
        if target_lang == "en":
            # Translate Tamil/Hindi to English
            if "தெருவில் பெரிய பள்ளம்" in text or "தெருவில் ஒரு பெரிய பள்ளம்" in text or "பள்ளம் உள்ளது" in text:
                return "There is a large pothole on our street"
            if "குப்பை நிறைய உள்ளது" in text or "குப்பை நிறைய இருக்கு" in text or "குப்பை" in text:
                return "There is a lot of garbage on our street"
            if "புகார் எங்கே" in text or "புகார்" in text:
                return "Where is my complaint?"
            return text
        else:
            # Translate English to Target Language
            if target_lang == "ta":
                if "help you report" in text or "location" in text:
                    return "உங்கள் புகாரைப் பதிவு செய்ய நான் உதவுகிறேன். உங்கள் இருப்பிடத்தைப் பகிர முடியுமா?"
                if "track" in text or "id" in text:
                    return "நிச்சயமாக! உங்கள் புகார் ஐடியை வழங்கவும்."
                if "cancelled" in text:
                    return "நான் உங்கள் தற்போதைய உரையாடலை ரத்து செய்துள்ளேன்."
                return f"[ta] {text}"
            elif target_lang == "hi":
                if "help you report" in text or "location" in text:
                    return "मैं आपकी शिकायत दर्ज करने में मदद कर सकता हूँ। क्या आप स्थान साझा कर सकते हैं?"
                return f"[hi] {text}"
            return f"[{target_lang}] {text}"

ai_service = AIService()
