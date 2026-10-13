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


# Course code, with one field added for the project (tools).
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
    # Project code: the names of the agent's tools that this task may use.
    # Empty means the agent's tools (CrewAI's behaviour).
    tools: list = field(default_factory=list)


# Course code, extended for the project (task-level tools).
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
    # Project code: the task gets the tools listed in its definition, taken from
    # the agent. A listed tool the agent does not have is skipped, so without
    # the knowledge base the rule tasks get no rag_query. In hierarchical mode
    # tasks have no agent (the manager delegates them), so they get no tools.
    # This was added when the Kravkontrollant had two tools (rag_query and
    # datum_kontroll), to limit each task to one of them. In the final crew each
    # agent has at most one tool, so it makes no difference to the runs.
    tools = [t for t in agent.tools if t.name in definition.tools] if agent else []

    task = Task(
        description=definition.description,
        expected_output=definition.expected_output,
        agent=agent,
        tools=tools,  # Project code.
    )

    return task


# Project code: the course's research, write and review tasks are replaced by
# the project's six tasks. In sequential mode CrewAI passes the output of every
# earlier task on to the next one as context.
def get_tasks() -> list[TaskDefinition]:
    """
    Return the task definitions for the project crew.

    The 3B model manages one tool call per task, so the work is split into
    small steps, each feeding the next:
    1. Search: assignments matching the candidate's preferences
    2-4. Rules: one fixed question per agreement rule, the same with and
         without the knowledge base (the retrieval questions from report 4.1)
    5. Check: each requirement per assignment
    6. Answer: the message to the candidate

    {topic} is the candidate's needs analysis.

    Returns:
        List of TaskDefinition objects in pipeline order.
    """
    # {topic} is replaced by CrewAI with the needs analysis given to kickoff().
    # Tasks that need the candidate's details start with it.
    behov = "Candidate's needs analysis:\n{topic}\n\n"

    # Task 1: search for assignments that match the candidate's wishes.
    sok_task = TaskDefinition(
        description=(
            behov + "Search for assignments with uppdrag_sok. Give it the candidate's "
            "geography and availability period as two dates YYYY-MM-DD."
        ),
        expected_output="The assignments returned by uppdrag_sok.",
        agent_role="Uppdragsresearcher",
        tools=["uppdrag_sok"],
    )

    # Tasks 2-4: one task per agreement rule, each with one fixed question.
    # The questions are the same with and without the knowledge base, and are
    # the ones used in the retrieval evaluation. The list comprehension builds
    # one TaskDefinition per question.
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

    # Task 5: the Konsultchef checks each assignment against the rules from
    # tasks 2-4 and the assignment's own requirements.
    kontroll_task = TaskDefinition(
        description=(
            behov + "Check each assignment from the search against the three agreement "
            "rules and the assignment's own requirements (Krav). "
            "Verdicts: met, not met, conditional (not met today but can be met "
            "before the assignment starts) or unclear (information missing)."
        ),
        expected_output=(
            "Per assignment: each requirement with verdict and a short reason that "
            "names the rule."
        ),
        agent_role="Konsultchef",
    )

    # Task 6: the Konsultchef writes the answer to the candidate.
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

    # *regel_tasks unpacks the three rule tasks into the list: six tasks in order.
    return [sok_task, *regel_tasks, kontroll_task, svar_task]
