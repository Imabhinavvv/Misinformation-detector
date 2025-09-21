from bs4 import BeautifulSoup
import re




def html_to_text(html: str) -> str:
    """Extract visible text from HTML using BeautifulSoup."""
    soup = BeautifulSoup(html, "html.parser")
    # remove scripts/styles
    for s in soup(["script", "style", "noscript"]):
        s.extract()
    text = soup.get_text(separator=' ')
    # collapse whitespace
    text = re.sub(r"\s+", ' ', text).strip()
    return text