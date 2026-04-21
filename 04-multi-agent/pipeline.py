from rich import print

from agent import (
    build_reader_agent,
    build_search_agent,
    critic_prompt_chain,
    writer_chain,
)


def print_step(step_no: int, title: str) -> None:
    line = "=" * 60
    print(f"\n{line}")
    print(f"Step {step_no}: {title}")
    print(line)


def research_pipeline(topic: str) -> dict:
    state: dict = {}

    # Step 1: Search
    print_step(1, "Searching for information...")
    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {
            "messages": [
                ("user", f"Find recent, reliable, and detailed information about: {topic}")
            ]
        }
    )

    state["search_result"] = search_result["messages"][-1].content
    print("\nSearch Result (raw output):\n")
    print(state["search_result"])
    print("\n✓ Search completed. Stored in state['search_result'].")

    # Step 2: Reader agent
    print_step(2, "Reading and extracting insights...")
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    (
                        f"Based on the following search results about '{topic}', "
                        "pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n{state['search_result'][:800]}"
                    ),
                )
            ]
        }
    )

    state["scraped_content"] = reader_result["messages"][-1].content
    print("\nScraped Content:\n")
    print(state["scraped_content"])

    # Step 3: Writer agent
    print_step(3, "Writing the report...")
    research_combined = (
        f"Search Result:\n{state['search_result']}\n\n"
        f"Scraped Content:\n{state['scraped_content']}"
    )
    state["report"] = writer_chain.invoke(
        {
            "topic": topic,
            "research": research_combined,
        }
    )

    print("\nGenerated Report:\n")
    print(state["report"])

    # Step 4: Critic agent
    print_step(4, "Critiquing the report...")
    state["critique"] = critic_prompt_chain.invoke({"report": state["report"]})

    print("\nCritic Feedback:\n")
    print(state["critique"])

    return state


if __name__ == "__main__":
    research_pipeline("The impact of AI on the job market")
