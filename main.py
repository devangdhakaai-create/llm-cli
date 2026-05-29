# main.py — CLI entry point
# Run: python main.py ask "Hello"
#       python main.py session
#       python main.py history

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich import print as rprint
from llm_cli.gemini import ask_gemini
from llm_cli.history import save_message, load_history, clear_history
from llm_cli.token_counter import count_tokens

app = typer.Typer(help="🤖 LLM CLI — Token-efficient Gemini chatbot")
console = Console()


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

    # Show response as Markdown in terminal
    console.print(Panel(Markdown(response), title="[green]Assistant", border_style="green"))
    console.print(f"[dim]Tokens used: {tokens_used}[/]")

    # Save to history
    save_message("user", question)
    save_message("assistant", response)


@app.command()
def session(
    system: str = typer.Option("You are a helpful assistant.", help="System prompt"),
    max_tokens: int = typer.Option(500, help="Max tokens per response"),
):
    """Interactive chat session — type 'exit' to quit"""
    console.print(Panel("[bold green]LLM CLI Session Started[/]\nType [yellow]exit[/] to quit", border_style="green"))

    # Load existing history as context (token efficient — only last 10 messages)
    history = load_history(limit=10)
    messages = [{"role": m["role"], "content": m["content"]} for m in history]

    total_tokens = 0

    while True:
        # Get user input
        user_input = console.input("[bold yellow]You: [/]").strip()

        if user_input.lower() in ("exit", "quit", "q"):
            console.print(f"[dim]Session ended. Total tokens used: {total_tokens}[/]")
            break

        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        with console.status("[cyan]Thinking..."):
            response, tokens_used = ask_gemini(
                user_input, system, max_tokens, messages=messages
            )

        total_tokens += tokens_used
        messages.append({"role": "assistant", "content": response})

        console.print(f"\n[bold green]Assistant:[/]")
        console.print(Markdown(response))
        console.print(f"[dim]Tokens: {tokens_used} | Total: {total_tokens}[/]\n")

        # Save to persistent history
        save_message("user", user_input)
        save_message("assistant", response)


@app.command()
def history(limit: int = typer.Option(20, help="Number of messages to show")):
    """Show past conversation history"""
    messages = load_history(limit=limit)
    if not messages:
        console.print("[yellow]No history found.[/]")
        return

    for msg in messages:
        color = "yellow" if msg["role"] == "user" else "green"
        console.print(f"[{color}]{msg['role'].upper()}:[/] {msg['content'][:100]}...")


@app.command()
def clear():
    """Clear conversation history"""
    clear_history()
    console.print("[green]✅ History cleared.[/]")


if __name__ == "__main__":
    app()
