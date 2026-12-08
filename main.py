
import re

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(
    title="BookGuard AI",
    description="Kitap bilgi ve içerik analiz sunucusu",
    version="1.0.0"
)


# ----------------------------------
# MODELLER
# ----------------------------------

class Book(BaseModel):
    title: str
    author: str = "Bilinmiyor"
    isbn: str = ""


class TextAnalysisRequest(BaseModel):
    text: str


# ----------------------------------
# ANALİZ KATEGORİLERİ
# ----------------------------------

CATEGORY_TERMS = {
    "violence": {
        "name": "Şiddet",
        "terms": [
            "öldür", "vur", "saldır", "silah",
            "yarala", "işkence", "kavga", "boğ"
        ]
    },
    "profanity": {
        "name": "Argo ve küfür",
        "terms": [
            "salak", "aptal", "lanet", "kahret",
            "defol", "pislik", "hakaret"
        ]
    },
    "fear": {
        "name": "Korku",
        "terms": [
            "kork", "dehşet", "kabus", "hayalet",
            "canavar", "ürküt", "panik", "tehdit"
        ]
    },
    "sexual_content": {
        "name": "Cinsel içerik",
        "terms": [
            "cinsellik", "öpüş", "çıplak",
            "taciz", "istismar", "mahrem"
        ]
    },
    "substances": {
        "name": "Alkol ve madde",
        "terms": [
            "alkol", "içki", "sarhoş", "sigara",
            "tütün", "uyuşturucu", "esrar",
            "kokain", "bağımlılık"
        ]
    }
}


# ----------------------------------
# ANA SAYFA
# ----------------------------------

@app.get("/")
def home():
    return {
        "project": "BookGuard AI",
        "status": "Sunucu çalışıyor!"
    }


# ----------------------------------
# BAĞLANTI TESTİ
# ----------------------------------

@app.get("/health")
def health():
    return {
        "status": "ok"
    }


# ----------------------------------
# KİTAP BİLGİLERİNİ ALMA
# ----------------------------------

@app.post("/analyze")
def analyze_book(book: Book):

    categories = {}

    for key, category in CATEGORY_TERMS.items():
        categories[key] = {
            "name": category["name"],
            "status": "analiz bekleniyor"
        }

    return {
        "success": True,
        "book": {
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn
        },
        "analysis": {
            "completed": False,
            "message": (
                "Kitap bilgileri alındı. "
                "Gerçek içerik analizi henüz yapılmadı."
            ),
            "categories": categories,
            "age_recommendation": None
        }
    }


# ----------------------------------
# METİN İÇERİK ANALİZİ
# ----------------------------------

@app.post("/analyze-text")
def analyze_text(request: TextAnalysisRequest):

    text = request.text.lower()

    if not text.strip():
        return {
            "success": False,
            "message": "Analiz edilecek metin boş."
        }

    if len(text) > 100000:
        return {
            "success": False,
            "message": "Metin çok uzun. Bölümlere ayrılmalı."
        }

    results = {}

    for key, category in CATEGORY_TERMS.items():

        detected = []

        for term in category["terms"]:

            matches = re.findall(
                rf"(?<!\w){re.escape(term)}\w*",
                text
            )

            if matches:
                detected.append({
                    "term": term,
                    "count": len(matches)
                })

        total = sum(
            item["count"] for item in detected
        )

        if total >= 10:
            level = "Yüksek gösterge"
        elif total >= 4:
            level = "Orta gösterge"
        elif total >= 1:
            level = "Düşük gösterge"
        else:
            level = "Gösterge bulunamadı"

        results[key] = {
            "name": category["name"],
            "count": total,
            "level": level,
            "detected_terms": detected
        }

    return {
        "success": True,
        "analysis": results,
        "text_length": len(text),
        "age_recommendation": None,
        "warning": (
            "Bu sonuçlar kelime tabanlı ön taramadır. "
            "Bağlam ve anlam değerlendirmesi yapılmamaktadır."
        )
    }
