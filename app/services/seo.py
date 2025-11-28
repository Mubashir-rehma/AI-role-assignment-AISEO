from typing import Dict
import re

def validate_and_refine(article_data: Dict) -> Dict:
    """
    Validates the generated article for SEO best practices and refines if necessary.
    """
    print("Starting SEO Validation...")
    
    html_content = article_data.get("article_html", "")
    metadata = article_data.get("seo_metadata", {})
    keywords = article_data.get("keyword_analysis", {})
    primary_keyword = keywords.get("primary_keyword", "")
    
    validation_log = []
    
    # 1. Check Word Count (approximate)
    word_count = len(re.findall(r'\w+', re.sub(r'<[^>]+>', '', html_content)))
    if word_count < 1000:
        validation_log.append(f"Warning: Article is too short ({word_count} words). Target: 1500+.")
    else:
        validation_log.append(f"Pass: Word count is good ({word_count} words).")

    # 2. Check Primary Keyword in Title
    if primary_keyword.lower() not in metadata.get("title", "").lower():
        validation_log.append("Warning: Primary keyword missing from Title.")
    else:
        validation_log.append("Pass: Primary keyword found in Title.")

    # 3. Check H1 Tag
    if "<h1>" not in html_content:
        validation_log.append("Error: Missing H1 tag.")
    else:
        validation_log.append("Pass: H1 tag present.")

    # 4. Check Links
    link_count = html_content.count("<a href=")
    if link_count < 3:
        validation_log.append(f"Warning: Low number of links ({link_count}). Target: 5+.")
    else:
        validation_log.append(f"Pass: Good number of links ({link_count}).")

    # Calculate Quality Score
    score = 100
    
    # Deduct points for issues
    if word_count < 1000:
        score -= 20
    if primary_keyword.lower() not in metadata.get("title", "").lower():
        score -= 20
    if "<h1>" not in html_content:
        score -= 20
    if link_count < 3:
        score -= 10
    if not article_data.get("faq_section"):
        score -= 10
        validation_log.append("Warning: Missing FAQ section.")
    else:
        validation_log.append("Pass: FAQ section present.")

    # Ensure score is within 0-100
    score = max(0, min(100, score))
    
    validation_log.append(f"Final Quality Score: {score}/100")

    # Add validation log and score to the result
    article_data["seo_validation_log"] = validation_log
    article_data["quality_score"] = score
    
    print("SEO Validation Completed.")
    for log in validation_log:
        print(f"- {log}")
        
    return article_data
