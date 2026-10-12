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

    The pipeline runs in three steps, each feeding the next:
    1. Search: assignments matching the candidate's preferences
    2. Check: each requirement per assignment, from the agreement and the assignment
    3. Answer: the message to the candidate

    {topic} is the candidate's needs analysis.

    Returns:
        List of TaskDefinition objects in pipeline order.
    """
    sok_task = TaskDefinition(
        description=(
            "Candidate's needs analysis:\n{topic}\n\n"
            "Search for assignments with uppdrag_sok. Give it the candidate's "
            "geography and availability period as two dates YYYY-MM-DD. "
            "Keep the assignments whose period lies within the candidate's "
            "availability. Do not judge the requirements."
        ),
        expected_output=(
            "One block per matching assignment: ID, region, town, ward, period, and "
            "the lines Krav, Önskad erfarenhet and Handlingar copied exactly from "
            "uppdrag_sok. Then one line listing assignments left out and why."
        ),
        agent_role="Uppdragsresearcher",
    )

    kontroll_task = TaskDefinition(
        description=(
            "Candidate's needs analysis:\n{topic}\n\n"
            "For each assignment from the previous step, check:\n"
            "A. The framework agreement RS 2022-03983: clinical experience after "
            "registration, CPR training (HLR) and quarantine after employment in "
            "the region (karens). Find out exactly what the agreement requires.\n"
            "B. The assignment's own requirements (Krav).\n"
            "Use datum_kontroll for every calculation between two dates. "
            "Verdicts: uppfyllt, ej uppfyllt, villkorat (not met today but can be "
            "met before the assignment starts) or oklart (information missing)."
        ),
        expected_output=(
            "Per assignment: each requirement with verdict and a short reason that "
            "names the rule or the date calculation. Then the agreement rules you "
            "used, quoted as you found them."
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

    return [sok_task, kontroll_task, svar_task]
