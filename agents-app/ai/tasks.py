"""Task definitions for the CrewAI-based agents app.

This module defines the task configuration dataclass and provides
functions to create CrewAI tasks from definitions. Students can
modify task descriptions and expected outputs to experiment with
different crew workflows.

Usage:
    from ai.tasks import get_tasks, create_task

    definitions = get_tasks()
    tasks = [create_task(d, agent) for d, agent in zip(definitions, agents)]
"""

from dataclasses import dataclass, field
from typing import Optional

from crewai import Task


@dataclass
class TaskDefinition:
    """Definition of a CrewAI task.

    Attributes:
        description: What the task requires the agent to do
        expected_output: Description of the expected result format
        agent_role: Role of the agent assigned to this task (used for matching)
        context_tasks: List of task descriptions that provide context to this task
        tools: Names of the agent's tools this task may use
    """

    description: str
    expected_output: str
    agent_role: str  # Role of the agent assigned to this task
    context_tasks: list = field(default_factory=list)
    tools: list = field(default_factory=list)  # Tool names; empty means the agent's tools


def create_task(definition: TaskDefinition, agent) -> Task:
    """
    Create a CrewAI Task from a definition.

    The resulting task MUST have description and expected_output matching the definition.

    Args:
        definition: TaskDefinition with description and expected output
        agent: The CrewAI Agent assigned to this task

    Returns:
        CrewAI Task instance
    """
    tools = [t for t in agent.tools if t.name in definition.tools] if agent else []

    task = Task(
        description=definition.description,
        expected_output=definition.expected_output,
        agent=agent,
        tools=tools,
    )

    return task


def get_tasks() -> list[TaskDefinition]:
    """
    Return the task definitions for the project crew.

    The 3B model manages one tool call per task, so the work is split into
    small steps, each feeding the next:
    1. Search: assignments matching the candidate's preferences
    2-4. Rules: one agreement rule each (from the knowledge base, when available)
    5-6. Dates: HLR date and end of employment against the assignments' start dates
    7. Check: each requirement per assignment
    8. Answer: the message to the candidate

    {topic} is the candidate's needs analysis.

    Returns:
        List of TaskDefinition objects in pipeline order.
    """
    behov = "Candidate's needs analysis:\n{topic}\n\n"

    sok_task = TaskDefinition(
        description=(
            behov + "Search for assignments with uppdrag_sok. Give it the candidate's "
            "geography and availability period as two dates YYYY-MM-DD."
        ),
        expected_output="The assignments returned by uppdrag_sok.",
        agent_role="Uppdragsresearcher",
        tools=["uppdrag_sok"],
    )

    regel_tasks = [
        TaskDefinition(
            description=(
                f"What does the framework agreement RS 2022-03983 say about {regel}? "
                "Search the agreement with one question in Swedish that contains "
                f"the Swedish term '{term}'."
            ),
            expected_output=(
                f"The agreement's rule on {regel}, quoted word for word with its "
                "section number, or 'not found'."
            ),
            agent_role="Kravkontrollant",
            tools=["rag_query"],
        )
        for regel, term in (
            ("the clinical experience required of a registered nurse", "legitimerad sjuksköterska"),
            ("CPR training", "HLR-utbildning"),
            ("quarantine for a consultant who has been employed in the region", "karens"),
        )
    ]

    hlr_datum_task = TaskDefinition(
        description=(
            behov + "Call datum_kontroll once: the candidate's HLR date first, then "
            "the start date of every assignment from the search."
        ),
        expected_output="The lines returned by datum_kontroll, copied exactly.",
        agent_role="Kravkontrollant",
        tools=["datum_kontroll"],
    )

    karens_datum_task = TaskDefinition(
        description=(
            behov + "Call datum_kontroll once: the end date of the candidate's latest "
            "employment in a region first, then the start date of every assignment "
            "from the search. If no employment in a region has ended, answer "
            "'No ended employment in a region' without calling the tool."
        ),
        expected_output="The lines returned by datum_kontroll, copied exactly.",
        agent_role="Kravkontrollant",
        tools=["datum_kontroll"],
    )

    kontroll_task = TaskDefinition(
        description=(
            behov + "Check each assignment from the search against the three agreement "
            "rules, the date calculations and the assignment's own requirements (Krav). "
            "Verdicts: met, not met, conditional (not met today but can be met "
            "before the assignment starts) or unclear (information missing)."
        ),
        expected_output=(
            "Per assignment: each requirement with verdict and a short reason that "
            "names the rule or the date calculation."
        ),
        agent_role="Kravkontrollant",
        tools=["datum_kontroll"],
    )

    svar_task = TaskDefinition(
        description=(
            behov + "Write the answer to the candidate, based on the requirement check. "
            "Offer only assignments where no requirement is not met."
        ),
        expected_output=(
            "1) Assignments to offer, with reason. 2) Assignments that are not "
            "possible, with the rule that stops each one. 3) Conditions and open "
            "questions: what the candidate must arrange or answer before starting."
        ),
        agent_role="Konsultchef",
    )

    return [
        sok_task, *regel_tasks, hlr_datum_task, karens_datum_task, kontroll_task, svar_task,
    ]
