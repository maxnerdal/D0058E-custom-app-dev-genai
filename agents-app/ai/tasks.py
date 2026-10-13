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
    2-4. Rules: one fixed question per agreement rule, the same with and
         without the knowledge base (the retrieval questions from report 4.1)
    5-7. Checks: one agreement rule each against the candidate and the assignments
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
                f"Answer the question '{fraga}' about the framework agreement "
                "RS 2022-03983. If you search, search with exactly this question."
            ),
            expected_output="The agreement's rule that answers the question.",
            agent_role="Kravkontrollant",
            tools=["rag_query"],
        )
        for fraga in (
            "Hur mycket klinisk erfarenhet krävs för en legitimerad sjuksköterska?",
            "När måste HLR-utbildningen vara genomförd?",
            "Hur lång karens gäller om konsulten har varit anställd i regionen?",
        )
    ]

    karens_task = TaskDefinition(
        description=(
            behov + "Apply the agreement's rule on quarantine (karens) after employment "
            "in a region, as you found it in the context. Which assignments from the "
            "search may the candidate not take because of it? If you do not know "
            "the rule, say so."
        ),
        expected_output=(
            "The assignments the candidate may not take because of karens, each with "
            "its region and the reason, or 'none'."
        ),
        agent_role="Konsultchef",
    )

    erfarenhet_task = TaskDefinition(
        description=(
            behov + "Apply the agreement's rule on clinical experience, as you found it "
            "in the context. Does the candidate have the clinical experience the "
            "agreement requires? If you do not know the rule, say so."
        ),
        expected_output="Yes or no, with the rule and the candidate's experience.",
        agent_role="Konsultchef",
    )

    hlr_task = TaskDefinition(
        description=(
            behov + "Apply the agreement's rule on CPR training (HLR), as you found it "
            "in the context. For each assignment from the search: is the candidate's "
            "HLR training met, not met, or conditional (not met today but can be met "
            "before the assignment starts)? If you do not know the rule, say so."
        ),
        expected_output="Per assignment: the verdict on HLR and the reason.",
        agent_role="Konsultchef",
    )

    svar_task = TaskDefinition(
        description=(
            behov + "Write the answer to the candidate, based on the three checks of "
            "the agreement's rules and on each assignment's own requirements (Krav). "
            "Do not offer an assignment that a check excluded."
        ),
        expected_output=(
            "1) Assignments to offer, with reason. 2) Assignments that are not "
            "possible, with the rule that stops each one. 3) Conditions and open "
            "questions: what the candidate must arrange or answer before starting."
        ),
        agent_role="Konsultchef",
    )

    return [sok_task, *regel_tasks, karens_task, erfarenhet_task, hlr_task, svar_task]
