from llama_index.llms.anthropic import Anthropic
from llama_index.core.agent import ReActAgent
from llama_index.core.tools import FunctionTool
from tools.insider import search_insider_transactions, get_top_buyers
import os
from dotenv import load_dotenv

load_dotenv()

# Define tool
insider_tool = FunctionTool.from_defaults(
    fn=search_insider_transactions,
    name="search_insider_transactions",
    description="""Search Swedish insider transactions. 
    Use this to find when executives buy or sell shares in their companies.
    Args:
        company: Company name (e.g. 'Skanska', 'Klarna')
        person: Person name
        transaction_type: 'Förvärv' for buys, 'Avyttring' for sells
        limit: Max results (default 10)
    """
)

# Initialize LLM
llm = Anthropic(
    model="claude-haiku-4-5-20251001",
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

top_buyers_tool = FunctionTool.from_defaults(
    fn=get_top_buyers,
    name="get_top_buyers",
    description="Get top insider buyers or sellers ranked by total transaction amount. Use this for broad questions about who has bought/sold the most."
)

# Create agent
agent = ReActAgent(
    tools=[insider_tool, top_buyers_tool],
    llm=llm,
    verbose=True
)

if __name__ == "__main__":
    import asyncio
    async def main():
        response = await agent.run("berätta om valunos insidertransaktioner")
        print(response)
    asyncio.run(main())
