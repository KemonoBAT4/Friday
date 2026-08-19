"""
tools/code_executor.py - Executes python code in a sandbox subprocess

Executes python code in a separate subparser with:
- configurable timeout (default 30s)
- capture stdout and stderr
- protection against infinite loops or errors

Does not isolate the sytstem environment (not a container)
For security reasons maybe add in the future: RestrictedPython or Docker sandbox
"""

import subprocess
import sys
import textwrap

from langchain_core.tools import tool

DEFAULT_TIMEOUT: int = 30 # seconds

@tool
def execute_python(code: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    """
    Executes python code and returns the output
    Use this tool when the users asks to execute a script, calculate something,
    test a function / method or verify a result
    
    Args:
        - code  : str -> the python code to execute (can also be on multiple rows)
        - timout: int -> max seconds of execution allowed

    Returns:
        stdout + stderr of the process, or the error/timout message
    """

    # dedents the code to handle extra indentation
    code = textwrap.dedent(code).strip()

    if (not code):
        return "Errore, nessun codice fornito."
    # #endif

    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
 
        output_parts = []
 
        if result.stdout.strip():
            output_parts.append(f"**Output:**\n```\n{result.stdout.strip()}\n```")
        # #endif
 
        if result.stderr.strip():
            label = "**Errori:**" if result.returncode != 0 else "**Warning:**"
            output_parts.append(f"{label}\n```\n{result.stderr.strip()}\n```")
        # #endif

        if result.returncode != 0 and not result.stdout and not result.stderr:
            output_parts.append(f"Il processo è uscito con codice {result.returncode} senza output.")
        # #endif

        if not output_parts:
            output_parts.append("Esecuzione completata senza output.")
        # #endif

        return "\n\n".join(output_parts)

    except subprocess.TimeoutExpired:
        return (
            f"Timeout: il codice ha superato i {timeout} secondi e "
            f"l'esecuzione è stata interrotta."
        )

    except FileNotFoundError:
        return "Errore: interprete Python non trovato."

    except Exception as e:
        return f"Errore nell'esecuzione: {e}"
    # #endtry
# #enddef execute_python
