# 🧠 NewsSense: AI News Intelligence Agent

NewsSense is a multi-agent system designed to help users track, verify, and summarize breaking news from across the web. It leverages a controller agent to route user requests to specialized agents for fetching trending topics, fact-checking claims, and summarizing articles.

## 🚀 Project Objective

The goal of this project is to build an intelligent news assistant that can:
- **Detect Trending Topics**: Identify and group trending news stories from various categories like tech, politics, and finance.
- **Fact-Check Claims**: Verify user-provided statements using a simulated Retrieval-Augmented Generation (RAG) system.
- **Summarize Content**: Condense lengthy news articles into concise, easy-to-read bullet points.
- **Provide a Seamless User Experience**: Offer an interactive chat interface for users to interact with the system.

## ✅ System Overview

NewsSense is built on a multi-agent architecture where a central controller agent delegates tasks to specialized agents.

### 🤖 Agents

1.  **Conversation Agent (Controller)**
    - **Role**: The main entry point for all user queries.
    - **Function**: It analyzes the user's intent and routes the request to the appropriate specialist agent.
    - **Intents Detected**: "Get Trending", "Verify Claim", "Summarize Topic".

2.  **Trending News Agent**
    - **Role**: Fetches and presents trending news headlines.
    - **Function**: Uses a `get_trending_news` tool to simulate a web search for headlines in a given category (e.g., 'tech'). It then groups and summarizes the findings.

3.  **Fact Checker Agent**
    - **Role**: Verifies the authenticity of user claims.
    - **Function**: Uses a `fact_check_claim` tool that simulates a RAG system to check a statement against a small, internal knowledge base.

4.  **News Summarizer Agent**
    - **Role**: Summarizes long-form text.
    - **Function**: Uses a `summarize_news` tool to condense a provided article into 3-5 key bullet points.

### 🗺️ System Diagram

```
User
 |
 ↓
🧠 Conversation Agent
 ├──> 📈 Trending News Agent ──> get_trending_news() [Simulates Websearch]
 ├──> ✅ Fact Checker Agent ───> fact_check_claim()  [Simulates RAG]
 └──> ✍️ News Summarizer Agent ─> summarize_news()
```

## ✨ Key Features

- **Multi-Agent Routing**: The controller agent intelligently hands off tasks to the correct specialist, making the system modular and scalable.
- **Structured I/O with Pydantic**: All agent inputs and outputs are validated using Pydantic models, ensuring data consistency and reliability.
- **Observability with Logfire**: Agent behavior, tool calls, and decisions are traced using Logfire for easy debugging and monitoring.
- **Interactive UI**: A user-friendly web interface built with Streamlit allows for easy interaction with the agent system.
- **Mocked Tools**: The system uses simulated tools for news retrieval, fact-checking, and summarization, allowing it to run without external API dependencies for these core functions.

## 🛠️ Setup and Installation

Follow these steps to set up and run the project locally.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd <your-repository-name>
```

### 2. Create a Virtual Environment

It's recommended to use a virtual environment to manage dependencies.

```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

### 3. Install Dependencies

Create a `requirements.txt` file with the following content:

```txt
openai-agents
streamlit
python-dotenv
logfire
```

Then, install the packages:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root of the project and add your AI model provider's credentials.

```env
BASE_URL="https://api.groq.com/openai/v1"
API_KEY="YOUR_API_KEY"
MODEL_NAME="llama3-8b-8192"
```

## ▶️ How to Run

### Running the Command-Line Test Script

To test the core agent logic and see the raw output in your terminal, run the `news_agents.py` script. This will execute a series of predefined queries to test each agent's functionality.

```bash
python news_agents.py
```

### Running the Streamlit Web Application

To launch the interactive user interface, run the `streamlit_app.py` file.

```bash
streamlit run streamlit_app.py
```

Open your web browser and navigate to the local URL provided by Streamlit (usually `http://localhost:8501`).