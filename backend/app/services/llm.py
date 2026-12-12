"""Cliente compartido de Claude. Todos los agentes lo usan para no duplicar configuración."""
import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
client = Anthropic()
