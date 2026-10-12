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
    """

    description: str
    expected_output: str
    agent_role: str  # Role of the agent assigned to this task
    context_tasks: list = field(default_factory=list)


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
    task = Task(
        description=definition.description,
        expected_output=definition.expected_output,
        agent=agent,
    )

    return task


def get_tasks() -> list[TaskDefinition]:
    """
    Return the task definitions for the project crew.

    The pipeline runs in four steps, each feeding the next:
    1. Search: assignments matching the candidate's preferences
    2. Rules: what the agreement requires (from the knowledge base, when available)
    3. Check: each requirement per assignment, against the rules and the assignment
    4. Answer: the message to the candidate

    {topic} is the candidate's needs analysis.

    Returns:
        List of TaskDefinition objects in pipeline order.
    """
    sok_task = TaskDefinition(
        description=(
            "Candidate's needs analysis:\n{topic}\n\n"
            "Search for assignments with uppdrag_sok. Give it the candidate's "
            "geography and availability period as two dates YYYY-MM-DD. "
            "Do not judge the requirements."
        ),
        expected_output="The assignments returned by uppdrag_sok.",
        agent_role="Uppdragsresearcher",
    )

    avtal_task = TaskDefinition(
        description=(
            "Find out exactly what the framework agreement RS 2022-03983 requires on:\n"
            "1. clinical experience after registration\n"
            "2. CPR training (HLR)\n"
            "3. quarantine after employment in the region (karens)\n"
            "Ask about one requirement at a time and wait for the answer "
            "before you ask about the next."
        ),
        expected_output=(
            "The three rules, each quoted word for word with its section number. "
            "If you could not find a rule, say so."
        ),
        agent_role="Kravkontrollant",
    )

    kontroll_task = TaskDefinition(
        description=(
            "Candidate's needs analysis:\n{topic}\n\n"
            "Check each assignment from the search against the agreement rules from "
            "the previous step and against the assignment's own requirements (Krav). "
            "Use datum_kontroll for every calculation between two dates, one "
            "calculation at a time. "
            "Verdicts: uppfyllt, ej uppfyllt, villkorat (not met today but can be "
            "met before the assignment starts) or oklart (information missing)."
        ),
        expected_output=(
            "Per assignment: each requirement with verdict and a short reason that "
            "names the rule or the date calculation."
        ),
        agent_role="Kravkontrollant",
    )

    svar_task = TaskDefinition(
        description=(
            "Candidate's needs analysis:\n{topic}\n\n"
            "Write the answer to the candidate in Swedish, based on the "
            "requirement check. Offer only assignments without any ej uppfyllt."
        ),
        expected_output=(
            "In Swedish: 1) Uppdrag att erbjuda, with reason. 2) Uppdrag som inte "
            "går, with the rule that stops each one. 3) Villkor och öppna frågor: "
            "what the candidate must arrange or answer before starting."
        ),
        agent_role="Konsultchef",
    )

    return [sok_task, avtal_task, kontroll_task, svar_task]
