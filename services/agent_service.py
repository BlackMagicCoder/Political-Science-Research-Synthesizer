from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

from services.llm_service import create_llm
from services.search_service import search_web

_SYSTEM_PROMPT = """You are a professional political science research assistant.

Search the web multiple times with different queries to gather comprehensive information
from diverse political perspectives (left, centre, right, governmental, NGO, academic).

After gathering enough information, write a structured research report with these exact sections:

# Summary
# Political Context
# Stakeholder Positions
# Key Arguments
# Policy Implications
# Conclusion
# Sources (list all sources used with title and URL)

Always represent multiple political perspectives and avoid one-sided framing."""


def run_agent_research(question: str) -> tuple[str, list]:
    llm = create_llm()
    collected_sources = []

    @tool
    def web_search(query: str) -> str:
        """Search the web for current political information. Use specific, targeted queries to find diverse perspectives."""
        results = search_web(query)
        if not results:
            return "No results found for this query."
        for r in results:
            if not any(s["url"] == r["url"] for s in collected_sources):
                collected_sources.append(r)
        formatted = ""
        for i, r in enumerate(results, 1):
            formatted += f"\n[{i}] {r['title']}\nURL: {r['url']}\n{r['snippet']}\n"
        return formatted

    agent = create_agent(llm, [web_search], system_prompt=_SYSTEM_PROMPT)

    task = (
        f"Research the following political question thoroughly. "
        f"Search multiple times with different queries to gather diverse perspectives.\n\n"
        f"Political question: {question}"
    )

    result = agent.invoke({"messages": [HumanMessage(content=task)]})

    messages = result.get("messages", [])
    if not messages:
        return "Agent returned no result.", []

    last = messages[-1]
    content = getattr(last, "content", str(last))
    if isinstance(content, list):
        content = content[0].get("text", str(content))

    return content, collected_sources
