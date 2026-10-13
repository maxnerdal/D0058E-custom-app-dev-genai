"""Agent definitions for the CrewAI-based agents app.

This module defines the agent configuration dataclass and provides
functions to create CrewAI agents from definitions. Students can
modify agent roles, goals, and backstories to experiment with
different agent behaviors.

Usage:
    from ai.agents import get_agents, create_agent

    definitions = get_agents()
    agents = [create_agent(d) for d in definitions]
"""

from dataclasses import dataclass, field
from typing import Optional

from crewai import LLM, Agent

# Project code: the project's own tools, defined in ai/tools.py.
from ai.tools import DatumKontrollTool, RAGQueryTool, UppdragSokTool

# Project code: maps the tool names used in the agent definitions below to the
# tool classes. create_agent() looks up each name here and creates the tool.
# datum_kontroll is registered but not given to any agent in the final crew.
TOOL_MAP = {
    "uppdrag_sok": UppdragSokTool,
    "rag_query": RAGQueryTool,
    "datum_kontroll": DatumKontrollTool,
}


# Course code.
@dataclass
class AgentDefinition:
    """Definition of a CrewAI agent.

    Attributes:
        role: The agent's role title (e.g., "Researcher")
        goal: What the agent aims to achieve
        backstory: Context for the agent's expertise and personality
        tools: List of tool names this agent can use
        allow_delegation: Whether the agent can delegate tasks to others
        verbose: Whether to enable verbose output during execution
    """

    role: str
    goal: str
    backstory: str
    tools: list = field(default_factory=list)
    allow_delegation: bool = False
    verbose: bool = True


# Course code.
def _get_llm_model_string() -> str:
    """
    Build the litellm-compatible model string.

    Newer versions of CrewAI use litellm, which requires a provider prefix
    (e.g., 'ollama/llama3.1' instead of just 'llama3.1'). This function
    reads the app config and constructs the correct model string.
    """
    import os
    from config import config

    backend = config.get("llm_backend", "ollama")
    model = config.get("llm_model", "llama3.1")

    # If model already has a provider prefix, use as-is
    if "/" in model:
        return model

    # Add provider prefix for litellm compatibility
    if backend == "ollama":
        base_url = config.get("ollama_base_url", "http://localhost:11434")
        # Set the base URL so litellm knows where to reach Ollama
        os.environ.setdefault("OLLAMA_API_BASE", base_url)
        return f"ollama/{model}"
    elif backend == "openai":
        return f"openai/{model}"
    elif backend == "gemini":
        return f"gemini/{model}"
    else:
        return model


# Course code, extended for the project (LLM settings, tools and max_iter).
def create_agent(definition: AgentDefinition, llm_client=None) -> Agent:
    """
    Create a CrewAI Agent from a definition.

    The resulting agent MUST have role, goal, and backstory matching the definition.

    Args:
        definition: AgentDefinition with role, goal, backstory
        llm_client: Optional LLM client override. If not provided, the model
                    string is built from config (with litellm provider prefix).

    Returns:
        CrewAI Agent instance
    """
    from config import config

    # Project code: an LLM object instead of only the model name, so that
    # temperature and max_tokens from config.json are used. max_tokens stops
    # runaway generation. timeout=600 gives the slow local model up to 10 minutes
    # per call.
    llm_model = llm_client or LLM(
        model=_get_llm_model_string(),
        temperature=config.get("temperature", 0.7),
        max_tokens=config.get("max_tokens", 1024),
        timeout=600,
    )
    # Project code: turn the agent's tool names into tool objects.
    tools = [TOOL_MAP[name]() for name in definition.tools]

    agent = Agent(
        role=definition.role,
        goal=definition.goal,
        backstory=definition.backstory,
        llm=llm_model,
        function_calling_llm=None,  # Force text-based tool calling (ReAct) for local models
        tools=tools,  # Project code: gives the agent its tools.
        allow_delegation=definition.allow_delegation,
        # Project code: at most this many think/tool rounds per task, so the agent
        # cannot loop forever.
        max_iter=config.get("max_iterations", 5),
        verbose=definition.verbose,
    )

    return agent


# Project code: the course's Researcher, Writer and Reviewer are replaced by the
# project's three agents.
def get_agents() -> list[AgentDefinition]:
    """
    Return the agent definitions for the project crew.

    The crew matches a nurse's needs analysis against assignments:
    - Uppdragsresearcher: finds assignments that match the candidate's preferences
    - Kravkontrollant: finds the agreement's rules in the knowledge base
    - Konsultchef: checks each assignment and decides what the candidate is told
      (manager in hierarchical mode)

    The environment variable KUNSKAPSBAS=0 removes rag_query from the
    Kravkontrollant, for the comparison without the knowledge base.

    Returns:
        List of AgentDefinition objects in pipeline order.
    """
    import os

    # The switch for the comparison with and without the knowledge base: with
    # KUNSKAPSBAS=0 the Kravkontrollant gets no tools and must answer from the
    # model's own knowledge.
    kontroll_tools = ["rag_query"] if os.environ.get("KUNSKAPSBAS", "1") == "1" else []

    # Finds assignments that match the candidate's wishes. Does not judge requirements.
    researcher = AgentDefinition(
        role="Uppdragsresearcher",
        goal="Find the assignments that match the candidate's period, geography and type of work",
        backstory=(
            "You work at a Swedish staffing agency for registered nurses. You know "
            "the regions and towns of Sweden and turn a candidate's wishes into a "
            "search. You only match on what the candidate wants. Whether the "
            "candidate meets the requirements is checked by someone else."
        ),
        tools=["uppdrag_sok"],
        allow_delegation=False,
        verbose=True,
    )

    # Looks up the framework agreement's rules in the knowledge base via rag_query.
    kontrollant = AgentDefinition(
        role="Kravkontrollant",
        goal="Find out exactly what the framework agreement requires of the consultant",
        backstory=(
            "You know the national framework agreement for agency staff in Swedish "
            "regions, RS 2022-03983. You never guess a rule. When you cannot find "
            "a rule you say so."
        ),
        tools=kontroll_tools,
        allow_delegation=False,
        verbose=True,
    )

    # Judges each assignment against the rules and writes the answer to the
    # candidate. In hierarchical mode crew.py makes this agent the manager.
    konsultchef = AgentDefinition(
        role="Konsultchef",
        goal=(
            "Check each assignment against the agreement's rules and its own "
            "requirements, and decide which assignments to offer the candidate"
        ),
        backstory=(
            "You are the consultant manager. You turn your specialists' results into "
            "a clear answer to the candidate: which assignments fit, which do not and "
            "why, and what the candidate must do before starting."
        ),
        tools=[],
        allow_delegation=False,
        verbose=True,
    )

    # The order is the task order in sequential mode.
    return [researcher, kontrollant, konsultchef]
