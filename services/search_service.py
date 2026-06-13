from ddgs import DDGS


def search_web(query, max_results=5):
    try:
        results = []
        with DDGS() as ddgs:
            for item in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": item.get("title"),
                    "url": item.get("href"),
                    "snippet": item.get("body"),
                })
        return results
    except Exception:
        return []
