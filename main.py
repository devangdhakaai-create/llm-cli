# main.py — CLI entry point
# Run: python main.py ask "Hello"
#       python main.py session
#       python main.py history

import typer  # CLI library for commands and arguments
from rich.console import Console  # terminal styling
from rich.markdown import Markdown  # render markdown in terminal
from rich.panel import Panel  # display boxed panels
from rich import print as rprint  # optional rich print
from llm_cli.grok import ask_gemini  # talk to the model provider
from llm_cli.history import save_message, load_history, clear_history  # history persistence
from llm_cli.token_counter import count_tokens  # optional token estimation

app = typer.Typer(help="🤖 LLM CLI — Token-efficient Gemini chatbot")  # create Typer app
console = Console()  # single Rich console instance


@app.command()
def ask(
    question: str = typer.Argument(..., help="Your question"),
    system: str = typer.Option("You are a helpful assistant.", help="System prompt"),
    max_tokens: int = typer.Option(500, help="Max response tokens"),
):
    """Single question — quick one-shot query"""
    console.print(Panel(f"[bold yellow]You:[/] {question}", border_style="dim"))

    with console.status("[cyan]Thinking..."):
        response, tokens_used = ask_gemini(question, system, max_tokens)
        # call provider with question and system prompt

    console.print(Panel(Markdown(response), title="[green]Assistant", border_style="green"))
    console.print(f"[dim]Tokens used: {tokens_used}[/]")

    save_message("user", question)  # store user question in history
    save_message("assistant", response)  # store assistant response


@app.command()
def session(
    system: str = typer.Option("You are a helpful assistant.", help="System prompt"),
    max_tokens: int = typer.Option(500, help="Max tokens per response"),
):
    """Interactive chat session — type 'exit' to quit"""
    console.print(Panel("[bold green]LLM CLI Session Started[/]\nType [yellow]exit[/] to quit", border_style="green"))

    history = load_history(limit=10)  # load only recent messages for efficiency
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    # convert stored history into provider message format

    total_tokens = 0  # track total session tokens

    while True:
        user_input = console.input("[bold yellow]You: [/]").strip()  # prompt user

        if user_input.lower() in ("exit", "quit", "q"):
            console.print(f"[dim]Session ended. Total tokens used: {total_tokens}[/]")
            break

        if not user_input:
            continue  # ignore blank input

        messages.append({"role": "user", "content": user_input})
        # add the user's message to session history

        with console.status("[cyan]Thinking..."):
            response, tokens_used = ask_gemini(
                user_input, system, max_tokens, messages=messages
            )
            # pass the whole conversation to provider

        total_tokens += tokens_used
        messages.append({"role": "assistant", "content": response})
        # store assistant reply in local conversation history

        console.print(f"\n[bold green]Assistant:[/]")
        console.print(Markdown(response))
        console.print(f"[dim]Tokens: {tokens_used} | Total: {total_tokens}[/]\n")

        save_message("user", user_input)  # persist user message
        save_message("assistant", response)  # persist model response


@app.command()
def history(limit: int = typer.Option(10, help="Number of messages to show")):
    """Show past conversation history"""
    messages = load_history(limit=limit)  # get stored history
    if not messages:
        console.print("[yellow]No history found.[/]")
        return

    for msg in messages:
        color = "yellow" if msg["role"] == "user" else "green"
        console.print(f"[{color}]{msg['role'].upper()}:[/] {msg['content'][:100]}...")
        # show first 100 chars of each saved message


@app.command()
def clear():
    """Clear conversation history"""
    clear_history()  # delete history file if present
    console.print("[green]✅ History cleared.[/]")


if __name__ == "__main__":
    app()  # run CLI app when file is executed directly
