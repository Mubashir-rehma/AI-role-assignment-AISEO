from typing import List
from app.schemas import SerpResult
from app.config import settings
from serpapi import GoogleSearch
import traceback

def analyze_serp(topic: str) -> List[SerpResult]:
    """
    Analyzes SERP for a given topic using SerpAPI.
    Falls back to mock if API key is missing or invalid.
    """
    if not settings.SERP_API_KEY or settings.SERP_API_KEY == "mock-key":
        print("Using Mock SERP Results (No API Key)")
        return mock_serp(topic)

    try:
        print(f"Fetching SERP results for: {topic}")
        params = {
            "q": topic,
            "api_key": settings.SERP_API_KEY,
            "engine": "google",
            "num": 10
        }
        
        search = GoogleSearch(params)
        results = search.get_dict()
        
        if "error" in results:
            print(f"SerpAPI Error: {results['error']}")
            return mock_serp(topic)

        organic_results = results.get("organic_results", [])
        serp_results = []
        
        for result in organic_results:
            serp_results.append(SerpResult(
                rank=result.get("position", 0),
                url=result.get("link", ""),
                title=result.get("title", ""),
                snippet=result.get("snippet", "")
            ))
            
        return serp_results

    except Exception as e:
        print(f"Error fetching SERP results: {e}")
        traceback.print_exc()
        return mock_serp(topic)

def mock_serp(topic: str) -> List[SerpResult]:
    """
    Mock data generation based on topic
    """
    results = []
    for i in range(1, 11):
        results.append(SerpResult(
            rank=i,
            url=f"https://example.com/{topic.replace(' ', '-')}-{i}",
            title=f"{i} Best {topic.title()} Strategies for 2025",
            snippet=f"Learn about the top {topic} trends and how to optimize your workflow. This guide covers everything you need to know about {topic}..."
        ))
    
    if results:
        results[0].title = f"The Ultimate Guide to {topic.title()} [Updated 2025]"
        results[1].title = f"What is {topic.title()}? A Comprehensive Overview"
        results[2].title = f"Top 10 Tools for {topic.title()}"
        
    return results

