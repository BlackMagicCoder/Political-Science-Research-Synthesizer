from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

_BALANCE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a political science media analyst. "
        "Assess the political perspective balance of the given sources in 1-2 sentences. "
        "Mention which perspective (left / centre / right / other) dominates and which is underrepresented. "
        "Be concise and neutral."
    )),
    ("human", "Research question: {question}\n\nSources used:\n{sources}"),
])

_FOLLOWUP_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a political science research advisor. "
        "Based on the research report, suggest exactly 3 specific follow-up research questions "
        "the user could explore next. "
        "Return only the 3 questions, one per line, no numbering or bullet points."
    )),
    ("human", "Original question: {question}\n\nReport:\n{report}"),
])


def analyze_perspective_balance(question: str, sources: list, llm) -> str:
    if not sources:
        return ""

    sources_text = "\n".join(
        f"- {s.get('title', '')} ({s.get('url', '')})" for s in sources
    )

    chain = _BALANCE_PROMPT | llm | StrOutputParser()
    try:
        return chain.invoke({"question": question, "sources": sources_text})
    except Exception:
        return ""


def suggest_followup_questions(question: str, report: str, llm) -> list:
    chain = _FOLLOWUP_PROMPT | llm | StrOutputParser()
    try:
        response = chain.invoke({
            "question": question,
            "report": report[:2000],
        })
        return [q.strip() for q in response.splitlines() if q.strip()][:3]
    except Exception:
        return []
