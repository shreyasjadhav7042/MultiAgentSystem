from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model = 'gemini-3.5-flash-lite'
)

def build_search_agent():
    return create_agent(
        model = llm,
        tools = [web_search],
        system_prompt="""
        You are a web search agent.

        1. Always use the web_search tool.
        2. Search for recent and reliable information.
        3. Return the complete tool output.
        4. Preserve every Title, URL and Snippet exactly.
        5. Do not summarize or remove URLs.
        6. Do not invent information.
        """
    )
    
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
       system_prompt="""
        You are a research reader agent.

        The user will provide search results containing URLs.

        1. Extract the actual URLs from the search results.
        2. Select the 3 most relevant URLs.
        3. Call scrape_url separately for each URL.
        4. Never ask the user to provide URLs.
        5. Extract important facts from scraped content.
        6. Identify contradictions and outdated information.
        7. Include the original URLs in your response.
        8. Never invent information.
        """
    )
    
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional. don't invent any information"""),
])

writer_chain = writer_prompt | llm | StrOutputParser() 

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}
{research}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser() 