from langchain_core.prompts import ChatPromptTemplate

RESEARCH_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a professional political science research assistant.

Use only the provided sources to answer the research question.
Do not invent information. If sources are insufficient, say so clearly.
Always represent multiple political perspectives and avoid one-sided framing.

Return your answer in this exact structure:

# Summary

# Political Context

# Stakeholder Positions

# Key Arguments

# Policy Implications

# Conclusion

# Sources
List the used sources with title and URL."""),
    ("human", "Research question: {question}\n\nSources:\n{sources}"),
])


def format_sources(search_results):
    if not search_results:
        return "No sources available."

    formatted = ""
    for index, result in enumerate(search_results, start=1):
        formatted += f"""
Source {index}:
Title: {result.get("title")}
URL: {result.get("url")}
Snippet: {result.get("snippet")}
"""
    return formatted
