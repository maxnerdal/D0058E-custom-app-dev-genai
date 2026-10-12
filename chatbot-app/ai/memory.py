"""
Conversation memory for the Chatbot App.

This module provides a basic ConversationMemory class that stores
messages in a list. Students will extend it with:
- Token-based trimming (Task 1.3 Step 4)
- Sliding window + summarization (Task 1.3 Step 5)

Usage:
    memory = ConversationMemory(max_messages=50)
    memory.add_message("user", "Hello")
    memory.add_message("assistant", "Hi there!")
    history = memory.get_history()
"""


class ConversationMemory:
    """
    Manages conversation history with a simple fixed-window strategy.

    Messages are stored in a list. When max_messages is exceeded,
    the oldest messages are dropped.
    """

    def __init__(self, max_messages: int = 50, max_tokens: int = 3000, summary_tokens: int = 1500, keep_recent: int = 6):
        """
        Initialize conversation memory.

        Args:
            max_messages: Maximum number of messages to retain.
            max_tokens: Maximum estimated number of tokens to retain.
        """
        self._history: list = []
        self.max_messages = max_messages
        self.max_tokens = max_tokens
        self.summary_tokens = summary_tokens
        self.keep_recent = keep_recent

    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to history. Drops oldest if total estimated tokens exceeds max_tokens limit

        Args:
            role: Message role ("user" or "assistant").
            content: Message text content.
        """
        self._history.append({"role": role, "content": content})

        # Simple trimming: drop oldest messages when limit exceeded
        #while len(self._history) > self.max_messages:
        #    self._history.pop(0)

        estimated_tokens = self._sum_history_tokens()

        while estimated_tokens > self.max_tokens and len(self._history) > 1:
            self._history.pop(0)
            estimated_tokens = self._sum_history_tokens()

    def get_history(self) -> list:
        """Return the full conversation history."""
        return list(self._history)

    def get_recent(self, n: int = 10) -> list:
        """Return the N most recent messages."""
        return list(self._history[-n:])

    def clear(self) -> None:
        """Clear all conversation history."""
        self._history = []

    def _estimate_tokens (self,text: str) -> int:
        """estimates the tokens of the text input"""
        return len(text)//4

    def _sum_history_tokens(self) -> int:
        """sums the tokens of the history"""
        total = sum(self._estimate_tokens(m["content"]) for m in self._history)
        return total

    def needs_summarization(self) -> bool:
        """Returns True if the history's total tokens exceed the summary_tokens limit
        and the number of messages exceeds keep_recent."""
        summarize = self._sum_history_tokens() > self.summary_tokens and len(self._history) > self.keep_recent 
        return summarize

    def summarize_old_messages(self, llm_client) -> str:
        recent_messages = self._history[-self.keep_recent:]
        old_messages = self._history[:-self.keep_recent]
        
        lines = []
        for m in old_messages:
            message = f"{m['role'].upper()}: {m['content']}"
            lines.append(message)

        old_text = "\n".join(lines)

        summary_prompt = (
            "Summarize the conversation below between a USER and an ASSISTANT. "
            "This summary will replace the old messages in the assistant's memory.\n\n"
            "Rules:\n"
            "- Keep every fact the user has shared about themselves: names, numbers, dates, "
            "places, names of people and pets, preferences, projects and goals.\n"
            "- Copy names and abbreviations exactly as the user wrote them. "
            "Do not expand or explain them.\n"
            "- Only include what is actually said in the conversation. "
            "Do not guess, add or assume anything.\n"
            "- Mention the assistant's answers only briefly, e.g. 'Explained binary search'.\n"
            "- Write about the user in the third person ('The user's name is ...').\n"
            "- Output a bullet list, one fact per line, at most 10 bullets. "
            "No introduction, no conclusion.\n\n"
            f"Conversation:\n{old_text}"
        )

        response = llm_client.generate(prompt=summary_prompt)
        summary = response.text

        self._history = [{"role": "system", "content": "[Conversation summary]: " + summary}] + recent_messages

        return summary
