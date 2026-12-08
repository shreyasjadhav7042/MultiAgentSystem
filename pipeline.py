from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
from tools import web_search

def run_research_pipeline(topic:str)->dict:
    state = {}
    
    # step 1 : Search Agent
    print("\n"+"-"*50)
    print("Step 1 - Search Agent is Working...")
    print("-"*50)
    
    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"find recent, reliable and detailed information about: {topic}")]
    })
    
    state["search_results"] = web_search.invoke(topic)
    
    print(f"\n Search Result :\n {state["search_results"]}")
    
    # Step 2 - Reader Agent
    print("\n"+"-"*50)
    print("Step 2 - Reader Agent is Scraping Top Resources...")
    print("-"*50)
    
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages":[("user",
             f"Based on the following search result about {topic},"
             f"Find the 3 most relevant URLs and scrape each one using your tool.\n\n"
             f"Search Results:\n{state['search_results']}"       
                    )]
    })
    state["scraped_results"]=reader_result['messages'][-1].text
    
    print(f"\n Scraped Result :\n {state["scraped_results"]}")
    
    # Step 3 - Writer Chain
    print("\n"+"-"*50)
    print("Step 3 - Writer is Drafting the Report...")
    print("-"*50)
    
    research_combined = (
        f"SEARCH RESULTS \n: {state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT \n: {state['scraped_results']}\n\n"
    )
    
    state["report"] = writer_chain.invoke({
        "topic":topic,
        "research":research_combined
    })
    
    print(f"\n Final Report: \n {state['report']}")
    
    # Step 4 - Critic Chain
    print("\n"+"-"*50)
    print("Step 4 - Critic is Reviwving...")
    print("-"*50)    
    
    state["feedback"] = critic_chain.invoke({
        "report": state["report"],
        "research": research_combined
    })
    
    print(f"\n Critic Report: \n {state['feedback']}")
    
    return state


if __name__ == "__main__":
    topic = input(f"\n Enter a Research Topic:")
    run_research_pipeline(topic)
    
    