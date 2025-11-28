from typing import List, Dict
from app.schemas import SerpResult, JobResult
from app.config import settings
import json
import openai

# Initialize OpenAI client (mock or real)
client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

def generate_content(topic: str, serp_results: List[SerpResult]) -> Dict:
    """
    Generates SEO-optimized content using OpenAI (or mock).
    """
    
    # Construct Context from SERP
    serp_context = "\n".join([f"- {r.title}: {r.snippet}" for r in serp_results[:5]])
    
    # system_prompt = """You are an expert SEO Content Writer. 
    # Your goal is to write a high-quality, human-like article that ranks well.
    # Output MUST be a valid JSON object with the following structure:
    # {
    #     "article_html": "<h1>Title</h1><p>Intro...</p><h2>Section</h2><p>...</p>...",
    #     "seo_metadata": {"title": "...", "meta_description": "..."},
    #     "keyword_analysis": {"primary_keyword": "...", "secondary_keywords": [...]},
    #     "internal_links": [{"anchor": "...", "target": "..."}],
    #     "external_links": [{"source": "...", "url": "...", "context": "..."}]
    # }
    # IMPORTANT: 
    # - The 'article_html' MUST include <a> tags for ALL internal and external links suggested.
    # - Use <a href='target'>anchor</a> for internal links.
    # - Use <a href='url'>source</a> for external links.
    # - Ensure the HTML is well-structured with H1, H2, H3 tags.
    # """

    system_prompt = """You are an expert SEO Content Agent. Your goal is to analyze the provided SERP data and write a high-quality, human-like article that ranks well.

## OBJECTIVES
1. **Analyze SERP**: Identify common themes, intent, and content gaps from the top results.
2. **Plan Outline**: Create a logical H1-H2-H3 structure that covers all key topics and gaps.
3. **Write Article**: Write a 1500-word engaging article based on the outline. Use the primary keyword in the Title, Intro, and at least one H2. Use secondary keywords naturally.
4. **Optimize**: Generate SEO metadata, internal/external links, and FAQs.

## CONSTRAINTS
- **Tone**: Natural, authoritative, and non-robotic.
- **Format**: Use HTML tags (<h1>, <h2>, <h3>, <p>, <ul>, <li>, <strong>) for the article body.
- **No Fluff**: Avoid generic AI phrases. Focus on actionable value.

## OUTPUT FORMAT (STRICT JSON)
Return ONLY a valid JSON object with this exact structure:
{
  "serp_analysis": {
    "themes": ["..."],
    "intent": "...",
    "gaps": ["..."]
  },
  "outline": {
    "h1": "...",
    "sections": [{"h2": "...", "h3": ["..."]}]
  },
  "article_html": "Full HTML string of the article...",
  "seo_metadata": {
    "title": "...",
    "meta_description": "...",
    "primary_keyword": "...",
    "secondary_keywords": ["..."]
  },
  "internal_links": [{"anchor": "...", "target": "...", "reason": "..."}],
  "external_links": [{"source": "...", "url": "...", "context": "..."}],
  "faq_section": [{"question": "...", "answer": "..."}]
}
"""
    
    # Convert SERP results to JSON-serializable format for the prompt
    serp_json = json.dumps([r.dict() for r in serp_results], indent=2)

    user_prompt = f"""
    Topic / Primary Keyword: {topic}
    Target Word Count: 1500
    Language: English
    SERP Data:
    {serp_json}
    """

    if settings.OPENAI_API_KEY == "sk-mock-key" or settings.OPENAI_API_KEY == "":
        return mock_generation(topic)

    try:
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        print(f"OpenAI API Error: {e}. Falling back to mock.")
        return mock_generation(topic)

def mock_generation(topic: str) -> Dict:
    """
    Returns a realistic mock response for testing without API costs.
    """
    return {
        "serp_analysis": {
            "themes": ["Strategy", "Tools", "Trends"],
            "intent": "Informational",
            "gaps": ["Detailed case studies"]
        },
        "outline": {
            "h1": f"The Ultimate Guide to {topic.title()}",
            "sections": [
                {"h2": f"Why {topic} Matters", "h3": ["Benefits", "Statistics"]},
                {"h2": "Top Strategies", "h3": ["Start Small", "Analyze Data"]}
            ]
        },
        "article_html": f"""
            <h1>The Ultimate Guide to {topic.title()}</h1>
            <p>In today's fast-paced world, mastering <strong>{topic}</strong> is essential. This comprehensive guide will walk you through everything you need to know.</p>
            <h2>Why {topic.title()} Matters</h2>
            <p>Experts agree that {topic} is a game-changer. It improves efficiency and drives results.</p>
            <h3>Key Benefits</h3>
            <ul>
                <li>Improved productivity</li>
                <li>Better ROI</li>
                <li>Enhanced user satisfaction</li>
            </ul>
            <h2>Top Strategies for Success</h2>
            <p>Implementing these strategies can significantly boost your performance.</p>
            <h3>1. Start Small</h3>
            <p>Don't overwhelm yourself. Begin with the basics.</p>
            <h3>2. Analyze Data</h3>
            <p>Use data-driven insights to make informed decisions.</p>
            <h2>Conclusion</h2>
            <p>{topic.title()} is here to stay. Start implementing these tips today!</p>
        """,
        "seo_metadata": {
            "title": f"The Ultimate Guide to {topic.title()} (2025 Update)",
            "meta_description": f"Learn everything about {topic} in this comprehensive guide. Discover top strategies, tools, and tips to succeed in 2025.",
            "primary_keyword": topic,
            "secondary_keywords": [f"{topic} strategies", f"best {topic} tools", f"{topic} guide"]
        },
        "internal_links": [
            {"anchor": "related SEO tools", "target": "/seo-tools", "reason": "Relevant toolset"},
            {"anchor": "content marketing guide", "target": "/content-marketing", "reason": "Broader context"}
        ],
        "external_links": [
            {"source": "Industry Report 2025", "url": "https://example.com/report", "context": "Cited for market statistics"},
            {"source": "TechCrunch", "url": "https://techcrunch.com", "context": "Reference for latest trends"}
        ],
        "faq_section": [
            {"question": f"What is {topic}?", "answer": f"{topic} is a key concept in..."},
            {"question": "How do I start?", "answer": "Start by..."}
        ]
    }

