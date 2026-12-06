"""Stocks shown in the app and collected by the daily pipeline."""

STOCKS = {
    "NVDA": {"name": "NVIDIA", "sub": "科技/AI 晶片"},
    "GOOG": {"name": "Alphabet (Google)", "sub": "科技/雲端與廣告"},
    "LLY": {"name": "Eli Lilly 禮來", "sub": "醫療健康/製藥"},
    "DRAM": {"name": "Roundhill 記憶體 ETF", "sub": "科技/記憶體晶片 ETF"},
    "ANT": {"name": "Anthropic", "sub": "科技/生成式 AI"},
    "MRNA": {"name": "Moderna 莫德納", "sub": "生技/mRNA 藥物與疫苗"},
    "IHAK": {"name": "iShares Cybersecurity and Tech ETF", "sub": "ETF/資安與科技"},
    "ISRG": {"name": "Intuitive Surgical 直覺外科", "sub": "醫療科技/手術機器人"},
    "ALGN": {"name": "Align Technology", "sub": "醫療科技/隱適美與數位牙科"},
    "META": {"name": "Meta Platforms", "sub": "科技/社群平台與廣告"},
    "VOO": {"name": "Vanguard S&P 500 ETF", "sub": "ETF/美國大型股"},
    "SPCX": {"name": "SpaceX", "sub": "航太/火箭與衛星通訊"},
}

ANALYSIS_MIN_BARS = 65
