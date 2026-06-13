from dotenv import load_dotenv

from services.llm_service import create_llm, build_research_chain
from services.prompt_service import format_sources
from services.search_service import search_web
from services.logger import log
from services.output_service import print_sources, print_result


def run_research(question):
    log("Start web search")
    search_results = search_web(question)
    print_sources(search_results)
    log("Search completed")

    if not search_results:
        return "No search results found. Please try a different question."

    llm = create_llm()
    chain = build_research_chain(llm)

    log("Generate answer")
    result = chain.invoke({
        "question": question,
        "sources": format_sources(search_results),
    })
    log("Finished")
    return result


def main():
    load_dotenv()
    question = input("Research question: ")
    result = run_research(question)
    print_result(result)


if __name__ == "__main__":
    main()
