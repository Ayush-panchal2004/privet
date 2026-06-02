import os
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Error: GOOGLE_API_KEY not found in .env file.")
    exit()

# --- IMPORTS ---
try:
    from google.adk.agents import Agent, SequentialAgent, ParallelAgent, LoopAgent
    from google.adk.models.google_llm import Gemini
    from google.adk.runners import InMemoryRunner
    from google.adk.tools import google_search, AgentTool, FunctionTool
    from google.genai import types
    print("✅ ADK components imported successfully.")
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Please ensure you have installed google-adk correctly.")
    exit()

# --- CONFIGURATION ---
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504]
)

# Use 'gemini-2.5-flash' if 'lite' is not available in your region
MODEL_NAME = "gemini-2.5-flash-lite" 

# --- SCENARIO 1: AGENT AS TOOL (Hierarchical) ---
async def run_agent_as_tool():
    print("\n--- 1. RUNNING AGENT-AS-TOOL ARCHITECTURE ---")
    
    # 1. Research Agent
    research_agent = Agent(
        name="ResearchAgent",
        model=Gemini(model=MODEL_NAME, api_key=api_key, retry_options=retry_config),
        instruction="You are a research agent. Use google_search to find 2-3 facts on the topic.",
        tools=[google_search],
        output_key="research_findings",
    )

    # 2. Summarizer Agent
    summarizer_agent = Agent(
        name="SummarizerAgent",
        model=Gemini(model=MODEL_NAME, api_key=api_key, retry_options=retry_config),
        instruction="Read these findings: {research_findings}. Create a bulleted summary.",
        output_key="final_summary",
    )

    # 3. Root Coordinator
    root_agent = Agent(
        name="ResearchCoordinator",
        model=Gemini(model=MODEL_NAME, api_key=api_key, retry_options=retry_config),
        instruction="""You are a coordinator. 
        1. Call ResearchAgent to find info. 
        2. Call SummarizerAgent to summarize it. 
        3. Present the summary.""",
        # Wrap sub-agents as tools
        tools=[AgentTool(research_agent), AgentTool(summarizer_agent)],
    )

    runner = InMemoryRunner(agent=root_agent)
    query = "What are the latest advancements in quantum computing?"
    print(f"User: {query}")
    await runner.run(query) # Changed run_debug to run for CLI clarity


# --- SCENARIO 2: SEQUENTIAL (Pipeline) ---
async def run_sequential():
    print("\n--- 2. RUNNING SEQUENTIAL ARCHITECTURE ---")

    # 1. Outline
    outline_agent = Agent(
        name="OutlineAgent",
        model=Gemini(model=MODEL_NAME, api_key=api_key, retry_options=retry_config),
        instruction="Create a blog outline with a Headline, Intro, 3 Sections, and Conclusion.",
        output_key="blog_outline",
    )

    # 2. Writer
    writer_agent = Agent(
        name="WriterAgent",
        model=Gemini(model=MODEL_NAME, api_key=api_key, retry_options=retry_config),
        instruction="Using this outline: {blog_outline}, write a short blog post.",
        output_key="blog_draft",
    )

    # 3. Editor
    editor_agent = Agent(
        name="EditorAgent",
        model=Gemini(model=MODEL_NAME, api_key=api_key, retry_options=retry_config),
        instruction="Edit this draft for clarity and flow: {blog_draft}",
        output_key="final_blog",
    )

    # Root Sequential
    root_agent = SequentialAgent(
        name="BlogPipeline",
        sub_agents=[outline_agent, writer_agent, editor_agent],
    )

    runner = InMemoryRunner(agent=root_agent)
    query = "Write a blog post about Multi-Agent Systems."
    print(f"User: {query}")
    await runner.run(query)


# --- SCENARIO 3: PARALLEL (Fan-Out / Fan-In) ---
async def run_parallel():
    print("\n--- 3. RUNNING PARALLEL ARCHITECTURE ---")

    # 1. Tech Researcher
    tech = Agent(
        name="TechResearcher",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="Research latest AI trends. Keep it concise.",
        tools=[google_search],
        output_key="tech_research",
    )

    # 2. Health Researcher
    health = Agent(
        name="HealthResearcher",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="Research latest Medical breakthroughs. Keep it concise.",
        tools=[google_search],
        output_key="health_research",
    )

    # 3. Finance Researcher
    finance = Agent(
        name="FinanceResearcher",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="Research latest Fintech trends. Keep it concise.",
        tools=[google_search],
        output_key="finance_research",
    )

    # 4. Aggregator
    aggregator = Agent(
        name="Aggregator",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="""Combine these reports into one summary:
        Tech: {tech_research}
        Health: {health_research}
        Finance: {finance_research}""",
        output_key="executive_summary",
    )

    # Parallel Team
    team = ParallelAgent(
        name="ResearchTeam",
        sub_agents=[tech, health, finance]
    )

    # Sequential Workflow (Team -> Aggregator)
    root_agent = SequentialAgent(
        name="ResearchSystem",
        sub_agents=[team, aggregator]
    )

    runner = InMemoryRunner(agent=root_agent)
    query = "Run the daily briefing."
    print(f"User: {query}")
    await runner.run(query)


# --- SCENARIO 4: LOOP (Iterative) ---
async def run_loop():
    print("\n--- 4. RUNNING LOOP ARCHITECTURE ---")

    # 1. Initial Writer
    writer = Agent(
        name="Writer",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="Write a very short story intro (50 words).",
        output_key="current_story",
    )

    # 2. Critic
    critic = Agent(
        name="Critic",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="""Review: {current_story}. 
        If it's good, say EXACTLY: "APPROVED".
        If not, give 1 specific feedback.""",
        output_key="critique",
    )

    # 3. Exit Function
    def exit_loop():
        return {"status": "approved", "message": "Story finished."}

    # 4. Refiner
    refiner = Agent(
        name="Refiner",
        model=Gemini(model=MODEL_NAME, api_key=api_key),
        instruction="""Story: {current_story}. Critique: {critique}.
        IF critique is "APPROVED", call exit_loop().
        ELSE rewrite the story to fix the critique.""",
        output_key="current_story",
        tools=[FunctionTool(exit_loop)],
    )

    # Loop
    loop = LoopAgent(
        name="RefinementLoop",
        sub_agents=[critic, refiner],
        max_iterations=3 
    )

    # Root
    root_agent = SequentialAgent(
        name="StorySystem",
        sub_agents=[writer, loop]
    )

    runner = InMemoryRunner(agent=root_agent)
    query = "Write a story about a magic map."
    print(f"User: {query}")
    await runner.run(query)


# --- MAIN MENU ---
async def main():
    while True:
        print("\n" + "="*30)
        print("   GOOGLE ADK ARCHITECTURES")
        print("="*30)
        print("1. Agent-as-Tool (Research Coordinator)")
        print("2. Sequential (Blog Pipeline)")
        print("3. Parallel (Executive Briefing)")
        print("4. Loop (Story Refiner)")
        print("q. Quit")
        
        choice = input("\nSelect a demo (1-4): ")
        
        if choice == '1': await run_agent_as_tool()
        elif choice == '2': await run_sequential()
        elif choice == '3': await run_parallel()
        elif choice == '4': await run_loop()
        elif choice.lower() == 'q': break
        else: print("Invalid choice.")

if __name__ == "__main__":
    asyncio.run(main())