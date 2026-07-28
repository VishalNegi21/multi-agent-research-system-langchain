from src.agents.agents import build_search_agent , build_reader_agent , writer_chain , critic_chain

def research_pipeline(topic : str) -> dict:
    state = {}    # state memory (temporary)

    #search agent working 
    print("\n"+" ="*50)
    print("step 1 - search agent is working ...")
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {
            "messages":[
                ("user" , f"find recent , reliable and detailed information about :{topic}")
            ]
        }
    )
    from pprint import pprint

    pprint(search_result["messages"])
    state["search_result"] = search_result["messages"][-1].content
    print("\n Search Result :" , state['search_result'])

    # reader/scraper agent
    print("\n"+" ="*50)
    print("step 2 - Reader agent is scraping top resources ...")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages":[
            {
                "role":"user",
                "content":  f"Based on the following search results about '{topic}', "
                            f"pick the most relevant URL and scrape it for deeper content.\n\n"
                            f"Search Results:\n{state['search_result'][:800]}"
            }
        ]
    })

    state['scraped_content'] = reader_result['messages'][-1].content
    print("\n Scraped content: \n" , state['scraped_content'])

    # Writer chain
    print("\n"+" ="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)

    research_combined = (
        f"Search Result :\n {state['search_result']} \n\n"
        f"Scraped Content : \n {state['scraped_content']}\n\n"
    )

    state['report'] =  writer_chain.invoke({
        "topic":topic,
        "research":research_combined
    })

    print("\n Final Report :" , state['report'])

    # critic chain
    print("\n"+" ="*50)
    print("step 4 - critic is reviewing the report ")
    print("="*50)

    state['feedback'] = critic_chain.invoke({
        "report":state['report']
    })

    print("\nCritic Report:\n" ,state['feedback'] )

    return state



