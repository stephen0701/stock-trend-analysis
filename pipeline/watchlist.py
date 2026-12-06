"""Stocks shown in the app and collected by the daily pipeline."""

STOCKS = {
    "NVDA": {
        "name": "NVIDIA", "sub": "科技/AI 晶片",
        "description": "提供 AI 運算、資料中心和遊戲所用的 GPU 與軟體。",
    },
    "GOOG": {
        "name": "Alphabet", "sub": "科技/雲端與廣告",
        "description": "Google 的母公司，業務包括搜尋廣告、YouTube 和 Google Cloud。",
    },
    "LLY": {
        "name": "Eli Lilly", "sub": "醫療健康/製藥",
        "description": "製藥公司，業務涵蓋糖尿病、肥胖症、癌症等領域。",
    },
    "DRAM": {
        "name": "Roundhill Memory ETF", "sub": "科技/記憶體晶片 ETF", "kind": "ETF",
        "description": "聚焦全球記憶體與儲存相關企業，包括 HBM、DRAM 和 NAND 供應商。",
    },
    "ANT": {
        "name": "Anthropic", "sub": "科技/生成式 AI",
        "description": "開發 Claude AI 模型，提供助理與 API 服務。",
    },
    "MRNA": {
        "name": "Moderna", "sub": "生技/mRNA 藥物與疫苗",
        "description": "運用 mRNA 技術開發疫苗與療法。",
    },
    "IHAK": {
        "name": "iShares Cybersecurity and Tech ETF", "sub": "ETF/資安與科技", "kind": "ETF",
        "description": "追蹤全球資安及相關科技公司組成的指數。",
    },
    "ISRG": {
        "name": "Intuitive Surgical", "sub": "醫療科技/手術機器人",
        "description": "開發 da Vinci 手術系統及相關器械，用於微創手術。",
    },
    "ALGN": {
        "name": "Align Technology", "sub": "醫療科技/隱適美與數位牙科",
        "description": "開發 Invisalign 隱形牙套和 iTero 口腔掃描設備。",
    },
    "META": {
        "name": "Meta Platforms", "sub": "科技/社群平台與廣告",
        "description": "經營 Facebook、Instagram 和 WhatsApp，廣告是主要業務之一。",
    },
    "VOO": {
        "name": "Vanguard S&P 500 ETF", "sub": "ETF/美國大型股", "kind": "ETF",
        "description": "追蹤 S&P 500 指數，涵蓋約 500 家美國大型企業。",
    },
    "SPCX": {
        "name": "SpaceX", "sub": "航太/火箭與衛星通訊",
        "description": "提供火箭發射與 Starlink 衛星網路服務。",
    },
}

ANALYSIS_MIN_BARS = 65
