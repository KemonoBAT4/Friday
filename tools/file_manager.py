"""
tools/file_manager.py - Reads, writes and file navigation

Available tools:
- read_file      -> reads the file content
- write_file     -> writes or overwrites the file
- list_directory -> kust the file of a folder
- file_info      -> file's info (file size, date modified, metadata)

Security limits: bynary files are rejected
Files bigger than `MAX_READ_BYTES` will be truncated
"""

import os
from datetime import datetime
from pathlib import Path

from langchain_core.tools import tool

MAX_READ_BYTES = 100_000  # ~ 100KB


@tool
def read_file(path: str) -> str:
    """
    Reads the content of a text file
    Use this tool when the users asks to read, analize or view the content of a file

    Args:
        - path: str -> file's absolute or relative path

    Returns:
        The content of a file as string, or an error message
    """

    try:
        p = Path(path).expanduser().resolve()

        if (not p.exists()):
            return f"Errore: il file '{path}' non esiste."
        # #endif

        if (not p.is_file()):
            return f"Errore: '{path}' è una cartella, non un file."
        # #endif

        size = p.stat().st_size

        if (size == 0):
            return f"Il file '{p.name}' è vuoto."
        # #endif

        content = p.read_bytes()

        try:
            text = content[:MAX_READ_BYTES].decode("utf-8")
        except UnicodeDecodeError:
            return f"Errore: '{p.name}' sembra un file binario — non leggibile come testo."
        # #endtry

        truncated = ""

        if size > MAX_READ_BYTES:
            truncated = f"\n\n[... file troncato a {MAX_READ_BYTES // 1000}KB su {size // 1000}KB totali ...]"
        # #endif

        return f"# {p.name}\n\n{text}{truncated}"

    except PermissionError:
        return f"Errore: permesso negato per '{path}'."

    except Exception as e:
        return f"Errore nella lettura di '{path}': {e}"
    # #endtry
# #enddef read_file

@tool
def write_file(path: str, content: str, overwrite: bool = False) -> str:
    """
    Writes or create a new text file.
    if the files already exists, requests overwrite=True to overwrite it
    Use this tool when the user asks to save, create or edit a file

    Args:
        - path     : str  -> file's path to write on
        - content  : str  -> the content to write
        - overwrite: bool -> if True overwrites the file if exists (default is False)

    Returns:
        confirm message or an error message
    """

    try:
        p = Path(path).expanduser().resolve()

        if (p.exists() and not overwrite):
            return (
                f"Il file '{p.name}' esiste già. "
                f"Vuoi sovrascriverlo? Se sì, chiedi di nuovo con overwrite=True."
            )
        # #endif

        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

        action = "sovrascritto" if p.exists() else "creato"
        return f"File {action}: '{p}' ({len(content)} caratteri)"

    except PermissionError:
        return f"Errore: permesso negato per scrivere in '{path}'."

    except Exception as e:
        return f"Errore nella scrittura di '{path}': {e}"
    # #endtry
# #enddef write_file

@tool
def list_directory(path: str = ".") -> str:
    """
    Lists the file and folders in a directory
    Use this tool when the users asks the content of a folder or
    wants to explore the structure of a filesystem

    Args:
        - path: str -> folder's path (default: current folder)

    Returns:
        Formatted list of files, folders with its size
    """

    try:
        p = Path(path).expanduser().resolve()

        if not p.exists():
            return f"Errore: la cartella '{path}' non esiste."
        # #endif

        if not p.is_dir():
            return f"Errore: '{path}' è un file, non una cartella."
        # #endif

        items = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))

        if not items:
            return f"La cartella '{p}' è vuota."
        # #endif

        lines = [f"📁 {p}\n"]
        for item in items:
            try:
                if item.is_dir():
                    lines.append(f"  📂 {item.name}/")
                else:
                    size = item.stat().st_size
                    size_str = (
                        f"{size}B" if size < 1024
                        else f"{size // 1024}KB" if size < 1024 ** 2
                        else f"{size // 1024 ** 2}MB"
                    )
                    lines.append(f"  📄 {item.name} ({size_str})")
                # #endif

            except PermissionError:
                lines.append(f"  🔒 {item.name} (accesso negato)")
            # #endtry
        # #endfor

        lines.append(f"\n{len(items)} elementi totali")
        return "\n".join(lines)

    except PermissionError:
        return f"Errore: permesso negato per '{path}'."

    except Exception as e:
        return f"Errore nell'accesso a '{path}': {e}"
    # #endtry
# #enddef list_directory

@tool
def file_info(path: str) -> str:
    """
    Returns the detailed file/folders's info
    Use this tool when the users asks the size, adte modified,
    or other details on a specific file

    Args:
        - path: str -> file's or folder's path
    
    Returns:
        Detailed infos of the file / folder
    """

    try:
        p = Path(path).expanduser().resolve()

        if not p.exists():
            return f"Errore: '{path}' non trovato."
        # #endif

        stat = p.stat()
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%d/%m/%Y %H:%M")
        created  = datetime.fromtimestamp(stat.st_ctime).strftime("%d/%m/%Y %H:%M")
        size     = stat.st_size

        size_str = (
            f"{size} bytes" if size < 1024
            else f"{size / 1024:.1f} KB" if size < 1024 ** 2
            else f"{size / 1024 ** 2:.1f} MB"
        )

        tipo = "Cartella" if p.is_dir() else f"File ({p.suffix or 'nessuna estensione'})"

        return (
            f"**{p.name}**\n"
            f"- Tipo:           {tipo}\n"
            f"- Percorso:       {p}\n"
            f"- Dimensione:     {size_str}\n"
            f"- Ultima modifica: {modified}\n"
            f"- Creazione:      {created}"
        )

    except PermissionError:
        return f"Errore: permesso negato per '{path}'."

    except Exception as e:
        return f"Errore: {e}"
    # #endtry
# #enddef file_info
