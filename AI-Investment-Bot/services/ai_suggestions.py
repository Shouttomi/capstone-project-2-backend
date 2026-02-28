def generate_local_ai_suggestions(stocks):
    """
   no api because costly
    """

    suggestions = []

    # Strong Buy candidates
    strong = [s for s in stocks if s["score"] >= 7]
    if strong:
        top = strong[:3]
        suggestions.append({
            "title": "High-Confidence Large Cap Picks",
            "tags": ["AI Score ≥ 7", "Stable Growth"],
            "description": (
                "Stocks like "
                + ", ".join(s["symbol"] for s in top)
                + " show strong fundamentals, high market capitalization, "
                  "and stable trading volumes, making them suitable for medium-term investment."
            ),
            "risk": "Low"
        })

    # Sector momentum
    sector_count = {}
    for s in stocks:
        sector_count[s["sector"]] = sector_count.get(s["sector"], 0) + 1

    hot_sector = max(sector_count, key=sector_count.get)
    suggestions.append({
        "title": f"{hot_sector} Sector Momentum",
        "tags": ["Sector Trend", "Market Breadth"],
        "description": (
            f"The {hot_sector} sector shows strong representation among "
            "top-ranked stocks, indicating institutional interest and sustained momentum."
        ),
        "risk": "Medium"
    })

    # High volume opportunities
    high_volume = sorted(stocks, key=lambda x: x["volume"], reverse=True)[:3]
    suggestions.append({
        "title": "High Liquidity Trading Opportunities",
        "tags": ["High Volume", "Active Trading"],
        "description": (
            "Stocks such as "
            + ", ".join(s["symbol"] for s in high_volume)
            + " have high trading volumes, suggesting strong market participation "
              "and better entry/exit opportunities."
        ),
        "risk": "Medium"
    })

    return suggestions
