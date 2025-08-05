import os
import json
import asyncio
from typing import List, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool

# Configure Logfire for tracing
import logfire
logfire.configure()
logfire.instrument_openai_agents()

# Load environment variables
load_dotenv()

BASE_URL = os.getenv("BASE_URL")
API_KEY = os.getenv("API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME")

if not BASE_URL or not API_KEY or not MODEL_NAME:
    raise ValueError("Please set BASE_URL, API_KEY, and MODEL_NAME in your .env file.")

client = AsyncOpenAI(base_url=BASE_URL, api_key=API_KEY)

# --- Pydantic Models for Structured I/O ---

class TrendingNews(BaseModel):
    topic: str
    headlines: List[str] = Field(description="A list of trending headlines for the given topic.")
    summary: str = Field(description="A brief summary of the trending topics.")

class FactCheckResult(BaseModel):
    claim: str
    is_verified: bool = Field(description="Whether the claim is verified as true or not.")
    evidence: str = Field(description="A summary of the evidence found to support or refute the claim.")

class NewsSummary(BaseModel):
    original_length: int = Field(description="The character count of the original article.")
    summary_points: List[str] = Field(description="A list of 3-5 bullet points summarizing the news.")

# --- Mock Tools ---

@function_tool
def get_trending_news(topic: str) -> str:
    """
    Simulates a web search to get trending news headlines for a specific topic.
    Valid topics are 'tech', 'politics', 'finance'.
    """
    print(f"Tool: Getting trending news for topic: {topic}")
    trending_data = {
        "tech": [
            "Meta announces new Llama 3 model, claims state-of-the-art performance.",
            "Apple in talks to integrate Google's Gemini into iPhone for AI features.",
            "AI startup 'Cognition' unveils Devin, the first AI software engineer.",
            "NVIDIA's GTC conference showcases next-gen Blackwell AI chips."
        ],
        "politics": [
            "UN Security Council debates new resolution on Gaza ceasefire.",
            "US Congress passes new spending bill, narrowly avoiding government shutdown.",
            "European Union proposes stricter regulations on AI usage in public services."
        ],
        "finance": [
            "Federal Reserve holds interest rates steady, citing persistent inflation.",
            "Global stock markets react to new trade tariffs between US and China.",
            "Cryptocurrency market sees high volatility as Bitcoin halving approaches."
        ]
    }
    # Return data as a JSON string
    return json.dumps(trending_data.get(topic.lower(), []))

@function_tool
def fact_check_claim(claim: str) -> str:
    """
    Simulates a RAG system to verify a claim against a small, internal knowledge base.
    """
    print(f"Tool: Fact-checking claim: {claim}")
    knowledge_base = {
        "apple acquire openai": "Sources suggest ongoing talks for a partnership, but there is no official confirmation of an acquisition. Reports from Bloomberg and The Verge indicate Apple is exploring using OpenAI's technology, not buying the company.",
        "meta new llm": "Yes, Meta has officially announced Llama 3, their latest large language model. They claim it outperforms other models in its class on several key benchmarks.",
        "elon musk grok": "Elon Musk's AI startup, xAI, has open-sourced their 'Grok-1' model. This is a significant update, making the model more accessible to researchers."
    }
    # Simple keyword matching
    for key, evidence in knowledge_base.items():
        if all(word in claim.lower() for word in key.split()):
            return json.dumps({"verified": True, "evidence": evidence})

    return json.dumps({"verified": False, "evidence": "No reliable information found to verify or refute this claim at this time."})

@function_tool
def summarize_news(article_text: str) -> str:
    """
    Simulates summarizing a long news article into key bullet points.
    """
    print(f"Tool: Summarizing article of length {len(article_text)}")
    # This is a mock; a real implementation would use an LLM for summarization.
    summary_points = [
        "The core issue discussed is the rapid advancement of AI technology.",
        "Key players like Meta, Google, and NVIDIA are pushing the boundaries of what's possible.",
        "The article highlights both the potential benefits and the ethical concerns surrounding AI development.",
        "Regulation and public discourse are identified as crucial next steps."
    ]
    return json.dumps({
        "original_length": len(article_text),
        "summary_points": summary_points
    })

# --- Specialist Agents ---

trending_news_agent = Agent(
    name="Trending News Agent",
    handoff_description="Use for finding and grouping trending news on a specific topic.",
    instructions="You are a specialist in finding trending news. Use the get_trending_news tool to fetch headlines for the user's requested topic. Then, present the headlines and a brief summary.",
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[get_trending_news],
    output_type=TrendingNews
)

fact_checker_agent = Agent(
    name="Fact Checker Agent",
    handoff_description="Use for verifying a specific claim or statement made by the user.",
    instructions="You are a specialist in fact-checking. Use the fact_check_claim tool to verify the user's statement. Clearly state whether the claim is verified and provide the supporting evidence.",
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[fact_check_claim],
    output_type=FactCheckResult
)

news_summarizer_agent = Agent(
    name="News Summarizer Agent",
    handoff_description="Use for summarizing a long piece of text or an article provided by the user.",
    instructions="You are a specialist in summarizing news articles. Use the summarize_news tool to condense the provided text into 3-5 key bullet points.",
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[summarize_news],
    output_type=NewsSummary
)

# --- Controller Agent ---

conversation_agent = Agent(
    name="Conversation Agent (Controller)",
    instructions="""
    You are the main controller for the NewsSense system. Your job is to understand the user's intent and route their request to the correct specialist agent.

    1.  If the user asks what's trending or for the latest news in a category (e.g., 'tech', 'politics'), hand off to the **Trending News Agent**.
    2.  If the user asks to verify a specific claim (e.g., 'Is it true that...?', 'Did X happen?'), hand off to the **Fact Checker Agent**.
    3.  If the user provides a long piece of text and asks for a summary, hand off to the **News Summarizer Agent**.
    4.  If the user's query is a simple greeting or doesn't fit any of the above, you can answer it yourself.

    Analyze the user's query and choose the appropriate handoff.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    handoffs=[trending_news_agent, fact_checker_agent, news_summarizer_agent]
)

# --- Main Function to Test the System ---

async def main():
    """
    Runs a series of test queries to demonstrate the functionality of the NewsSense agent system.
    """
    # Example queries designed to test each specialist agent and the controller
    queries = [
        "What's trending in tech today?",
        "Is it true that Apple is acquiring OpenAI?",
        "Please summarize this article for me: AI is rapidly changing the world. From new language models to AI-powered software engineering, the landscape is evolving at an unprecedented pace. Companies are investing billions, and the public is both excited and concerned about the future implications of this powerful technology.",
        "Hello, how are you today?"  # A conversational query to be handled by the controller
    ]

    for query in queries:
        print("\n" + "="*50)
        print(f"USER QUERY: {query}")
        print("="*50)

        try:
            # Run the main conversation agent with the user's query
            result = await Runner.run(conversation_agent, query)

            print("\nAGENT's FINAL RESPONSE:")
            # The final output will be a Pydantic model from a specialist or a string from the conversational agent.
            # We can print the raw Pydantic model or the string directly.
            print(result.final_output)

        except Exception as e:
            print(f"An error occurred during processing: {e}")

if __name__ == "__main__":
    asyncio.run(main())
