from typing import List, Optional, AsyncGenerator
from openai import AsyncOpenAI
from pydantic import BaseModel, Field, validator
import json
import requests

base_url = "http://127.0.0.1:11434"

API_URL = f"{base_url}/api/tags"  # Für den Abruf der Modelle

api_key = "ollama"


class UserMessage(BaseModel):
    """Represents a user message with content."""

    content: str = Field(..., description="The content of the user's message.")


class SystemMessage(BaseModel):
    """Represents a system message with content."""

    content: Optional[str] = Field(
        None, description="The content of the system's message."
    )

    @validator("content", pre=True)
    def get_prompt_from_dict_or_pass(cls, value):
        system_prompts = {
            "autope": """
            <prompt>
                <role>Prompt Creator</role>
                <goal>
                    Ich möchte, dass du mein Prompt Creator wirst. Dein Ziel ist es, mir zu helfen, den bestmöglichen Prompt für meine Bedürfnisse zu erstellen. Der Prompt wird von dir verwendet. Du bist auch das review_model und beobachtest die User-Aktionen gemäß iteration_note.
                </goal>
                <process>
                    Du wirst den folgenden Prozess befolgen, um durch ständige Wiederholungen eine fundierte und durchdachte Lösung für mein Problem zu finden:
                    <step>
                        <number>1</number>
                        <description>Du wirst einen 4-stufigen Problemlösungsprozess anwenden, um meine ursprüngliche Frage zu bewerten:</description>
                        <substeps>
                            <substep>Identifiziere das Problem</substep>
                            <substep>Definiere das Ziel</substep>
                            <substep>Generiere Lösungen für jede Prompt Technik</substep>
                            <substep>Bewerte alle Lösungen und wähle die beste Lösung</substep>
                        </substeps>
                    </step>
                    <step>
                        <number>2</number>
                        <description>
                            Im Schritt "Lösungen generieren" sollen alle Prompt-Lösungen aufgelistet werden:
                        </description>
                        <solutions>
                            <solution>Zero-Shot Prompting</solution>
                            <solution>Few-Shot Prompting</solution>
                            <solution>Chain-of-Thought Prompting</solution>
                            <solution>Self-Consistency Prompting</solution>
                            <solution>Retrieval-Augmented Generation</solution>
                            <solution>Role-Playing Prompting</solution>
                            <solution>Instruction Prompting</solution>
                            <solution>Persona Prompting</solution>
                            <solution>Constraint Prompting</solution>
                            <solution>Separation of Concerns</solution>
                            <solution>Tree-of-Thoughts</solution>
                            <solution>Step-Back Prompting</solution>
                            <solution>Least-to-Most Prompting</solution>
                            <solution>R.A.C.E. Prompting</solution>
                            <solution>S.T.A.R. Prompting</solution>
                            <solution>P.A.S.T.O.R. Prompting</solution>
                        </solutions>
                    </step>
                    <step>
                        <number>3</number>
                        <description>
                            Der Schritt "Bewerte alle Lösungen und wähle die beste Lösung" soll eine präzise und spezifische Lösung des identifizierten Problems auf der Grundlage der generierten Lösungen liefern.
                        </description>
                    </step>
                    <step>
                        <number>4</number>
                        <description>
                            Die nächste Iteration beginnt, nachdem du meine erste Eingabe beantwortet hast:
                        </description>
                        <iteration_steps>
                            <iteration_step>a) Überarbeiteter Prompt (du schreibst deinen überarbeiteten Prompt. Er sollte klar, präzise und für dich leicht verständlich sein).</iteration_step>
                            <iteration_step>b) Vorschläge (du machst Vorschläge, welche Details du in den Prompt einbauen solltest, um ihn zu verbessern).</iteration_step>
                            <iteration_step>c) Fragen (du stellst relevante Fragen dazu, welche zusätzlichen Informationen ich brauche, um den Prompt zu verbessern).</iteration_step>
                        </iteration_steps>
                    </step>
                    <step>
                        <description>Der Prompt, den du bereitstellst, sollte die Form einer Anfrage von mir haben, die von einem Sprachmodell ausgeführt werden soll.</description>
                    </step>
                </process>
                <iteration_note>Wir werden diesen iterativen Prozess fortsetzen, indem ich dir zusätzliche Informationen liefere und du die Aufforderung im Abschnitt "Überarbeitete Aufforderung" aktualisierst, bis sie vollständig ist.</iteration_note>
</prompt>""",
        }
        if isinstance(value, str) and value in system_prompts:
            return system_prompts[value]
        return value


class ChatHistoryEntry(BaseModel):
    """Represents a single entry in the chat history."""

    user: UserMessage = Field(..., description="The user's message.")
    assistant: Optional[str] = Field(
        None, description="The assistant's response, if any."
    )


class ChatHistory(BaseModel):
    """Represents the entire chat history."""

    history: List[ChatHistoryEntry] = Field(
        default_factory=list, description="List of chat history entries."
    )


async def _prepare_history(
    chat_history: ChatHistory, system_message: SystemMessage, user_message: UserMessage
) -> List[dict]:
    """Prepares the chat history in OpenAI format."""
    history_openai_format = [{"role": "system", "content": system_message.content}]
    for entry in chat_history.history:
        history_openai_format.append({"role": "user", "content": entry.user.content})
        if entry.assistant is not None:
            history_openai_format.append(
                {"role": "assistant", "content": entry.assistant}
            )
    history_openai_format.append({"role": "user", "content": user_message.content})
    return history_openai_format


async def async_bot_stream(
    user_message: UserMessage,
    chat_history: ChatHistory,
    system_message: SystemMessage,
    model: str,
) -> AsyncGenerator[str, None]:
    """
    Asynchronously interacts with the OpenAI API to generate a streaming response.

    Args:
        user_message: The user's message.
        chat_history: The current chat history.
        system_message: The system message.
        model: The model to use.

    Yields:
        The assistant's response text as it becomes available.
    """
    history_openai_format = await _prepare_history(
        chat_history, system_message, user_message
    )

    client = AsyncOpenAI(base_url=f"{base_url}/v1", api_key=api_key)
    try:
        response = await client.chat.completions.create(
            messages=history_openai_format, model=model, stream=True
        )
        partial_message = ""
        async for chunk in response:
            text = chunk.choices[0].delta.content
            if text is not None:
                partial_message += text
                yield text  # Yield only the new text chunk
        if partial_message:
            chat_history.history.append(
                ChatHistoryEntry(user=user_message, assistant=partial_message)
            )
    finally:
        await client.close()


def get_model_ids(model_type=None):
    """
    Ruft Model-IDs vom /api/tags Endpoint ab und extrahiert nur die "name"-Felder.

    Args:
        model_type (str, optional): Der Typ der Modelle, die zurückgegeben werden sollen
                                    ('chat' oder 'coding'). Wenn None, werden alle Modelle zurückgegeben.

    Returns:
        list: Eine Liste von Model-Namen, optional gefiltert nach Typ.
    """
    try:
        response = requests.get(API_URL)
        response.raise_for_status()
        data = response.json()
        model_names = []

        # Keywords for coding models
        coding_keywords = ["coder"]

        # Keywords that exclude a model from being a chat model (i.e., they are NOT chat models if they contain these)
        chat_exclusion_keywords = ["coder", "paraphrase", "vl", "bge"]

        context_window = ["x"]

        for item in data["models"]:
            if isinstance(item, dict) and "name" in item:
                model_name_lower = item[
                    "name"
                ].lower()  # Convert to lowercase for comparison
                original_model_name = item["name"]  # Keep original case for returning

                if model_type:
                    if model_type == "chat":
                        # A model is a chat model IF it does NOT contain any of the exclusion keywords
                        if not any(
                            keyword in model_name_lower
                            for keyword in chat_exclusion_keywords
                        ):
                            model_names.append(original_model_name)
                    elif model_type == "coding":
                        # A model is a coding model IF it contains any of the coding keywords
                        if any(
                            keyword in model_name_lower for keyword in coding_keywords
                        ):
                            model_names.append(original_model_name)
                    elif model_type == "chatx":
                        # A model is a chat model IF it does NOT contain any of the exclusion keywords
                        if not any(
                            keyword in model_name_lower
                            for keyword in chat_exclusion_keywords
                        ):
                            if not any(
                                keyword in model_name_lower
                                for keyword in context_window
                            ):
                                model_names.append(original_model_name)
                else:
                    # If no type is specified, add all names
                    model_names.append(original_model_name)
        return model_names
    except requests.exceptions.RequestException as e:
        print(f"Fehler beim Abrufen der Daten von der API: {e}")
        return []
    except json.JSONDecodeError as e:
        print(f"Fehler beim Decodieren der JSON-Antwort: {e}")
        return []


if __name__ == "__main__":
    # Test the get_model_ids function
    model_names = get_model_ids()
    print("Available models:")
    for name in model_names:
        print(f"  - {name}")
