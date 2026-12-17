#!/bin/bash
VENV_DIR=".venv"
ENV_FILE=".env"

if [ ! -d "$VENV_DIR" ]; then
    echo "Virtualenv not found. Creating a new virtualenv..."
    python -m venv "$VENV_DIR"
fi

OS="$(uname -s)"

case "$OS" in
    Linux*)
        echo "Activating the virtualenv for linux"
        source "$VENV_DIR/bin/activate"
        ;;

    MINGW*|MSYS*|CYGWIN*)
        echo "Activating the virtualenv for windows"
        source "$VENV_DIR/Scripts/activate"
        ;;

    *)
        echo "Os not recognized: $OS"
        exit 1
        ;;
esac

if [ ! -f "$ENV_FILE" ]; then
    echo "$ENV_FILE configuration file not found, creating a new empty $ENV_FILE file"

    cat > "$ENV_FILE" <<'EOF'
LLM_PROVIDER=auto
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
GEMINI_MODEL=gemini-3.1-flash-lite

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1:8b

TAVILY_API_KEY=
HF_HUB_OFFLINE=1
EOF

    echo "$ENV_FILE file created"
fi