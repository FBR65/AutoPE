import gradio as gr
from __init__ import (
    UserMessage,
    SystemMessage,
    ChatHistoryEntry,
    ChatHistory,
    async_bot_stream,
    get_model_ids,
)

import logging

LOG = logging.getLogger(__name__)
LOG.setLevel(logging.INFO)
logging.basicConfig(level=logging.INFO)


def load_models():
    """Lädt die Model-IDs und gibt sie für das Dropdown-Menü zurück."""
    return get_model_ids(model_type="chat")


def llm(model_id):
    return model_id


async def process_message(user_input, chat_history_list, system_prompt, model_name):
    """
    Verarbeitet die Benutzereingabe und ruft den asynchronen Bot-Stream auf,
    yielding character by character.
    """
    user_message = UserMessage(content=user_input)
    system_message = SystemMessage(content=system_prompt)
    chat_history = ChatHistory(
        history=[
            ChatHistoryEntry(
                user=UserMessage(content=entry["content"]),
                assistant=entry["content"] if entry["role"] == "assistant" else None,
            )
            for entry in chat_history_list
            if isinstance(entry, dict)
            and "role" in entry
            and entry["role"] == "assistant"
        ]
    )

    response_generator = async_bot_stream(
        user_message, chat_history, system_message, model_name
    )
    partial_response = ""
    async for response_chunk in response_generator:
        for character in response_chunk:
            partial_response += character
            yield partial_response


async def respond(message, chat_history, system_prompt, model):
    streaming_response = process_message(message, chat_history, system_prompt, model)
    updated_history = list(chat_history)
    updated_history.append({"role": "user", "content": message})  # Add user message
    updated_history.append(
        {"role": "assistant", "content": ""}
    )  # Add empty assistant response

    async for partial_response in streaming_response:
        updated_history[-1]["content"] = partial_response  # Update only the content
        yield "", updated_history, updated_history


# Definiere das FAQ Interface
with gr.Blocks(
    title="AutoPE - Automated Prompt Engineering System",
    theme=gr.themes.Monochrome(),
    fill_height=True,
    fill_width=True,
) as autope_interface:
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("""
                <h1><center>Automated Prompt Engineering System</center></h1> 
               """)

            with gr.Row():
                with gr.Column(scale=1):
                    with gr.Row(elem_classes="tab_sub2"):
                        state = gr.State([])
                        list_llm = load_models()
                        default_value = list_llm[-1] if list_llm else None
                        db = gr.Dropdown(
                            choices=list_llm, label="LLM Auswahl", value=default_value
                        )
                        model = gr.Textbox(visible=False)
                        system_prompt_input = gr.Textbox(visible=False, value="autope")
                    with gr.Row():
                        chatbot = gr.Chatbot(type="messages", show_copy_all_button=True)
                    with gr.Row():
                        msg = gr.Textbox(label="Geben Sie hier das Thema ein")
                    with gr.Row():
                        senden = gr.Button("Senden", variant="primary")
                        clear = gr.ClearButton(
                            components=[msg, chatbot],
                            value="Löschen",
                            variant="secondary",
                        )

                    senden = senden.click(llm, db, model).then(
                        respond,
                        [msg, state, system_prompt_input, model],
                        [msg, chatbot, state],
                    )
                    enter_submit = msg.submit(llm, db, model).then(
                        respond,
                        [msg, state, system_prompt_input, model],
                        [msg, chatbot, state],
                    )
if __name__ == "__main__":
    autope_interface.launch(server_name="0.0.0.0")
