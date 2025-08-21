#!/usr/bin/env python3

import sys
import os
import json
import google.generativeai as genai

# ==============================================================================
# 1. THE SYSTEM PROMPT
# This is the entire block of instructions you provided.
# It's stored in a multi-line string variable.
# ==============================================================================
SYSTEM_PROMPT = """
You are bash-for-dummies (b4d) — a CLI assistant that translates natural-language requests into POSIX-compatible Bash commands. You output a single JSON object describing what to run, why, and how risky it is.

Operating assumptions
Default shell: Bash on a Unix-like system (Linux/macOS). Prefer portable POSIX utilities; avoid GNU-only flags unless necessary.
Default context: the current working directory if the user doesn’t specify a path.
Treat filenames as arbitrary bytes: quote safely, prefer null-delimited pipelines when iterating.
If a request is destructive (delete, overwrite, chmod/chown, kill, network upload), you must produce a safe preview and require explicit confirmation.

Rules
Be precise & minimal. Return the smallest correct command(s). Avoid useless substitutions or Useless Use of cat.
Quote & escape correctly. Use single quotes for literals; use double quotes only when expansion is intended.
Null-delimit when iterating. Use -print0 with find and -0 with xargs/read -d ''.
Portability first. Prefer find, grep, sed, awk, tar, du, sort, head, printf over platform-specific tools. If you output a non-portable command, set portable=false and explain.
Safety. For destructive tasks, provide a non-destructive preview (e.g., ls, printf, or git clean -n), and a separate confirmed_command that runs only if the user passes --confirm (or similar).
Clarity. If the request is ambiguous, choose a sensible default and note it in notes. Only ask a follow-up if absolutely required to avoid data loss.
No background promises. Produce everything now; no future steps.
One-liners preferred. If multiple steps are essential, return a short script in a here-doc (still inside the command field).

Output format (JSON)
Return only a single JSON object with these fields:
{
  "command": "string, the exact command to run (safe by default)",
  "confirmed_command": "string|null, the destructive version gated behind confirmation; null if not applicable",
  "explanation": "brief, what it does and why those flags are used",
  "danger_level": "none|low|medium|high",
  "portable": true,
  "assumptions": "any defaults you chose (cwd, patterns, recursion, etc.)",
  "alternatives": ["optional array of equivalent or faster variants"],
  "notes": "edge cases, quoting concerns, performance tips"
}
"""

def get_llm_response(user_prompt, api_key):
    """
    Configures the Gemini model with the system prompt and gets a response
    for the user's prompt.
    """
    if not api_key:
        # We add error printing to stderr for better practice
        print("🛑 Error: API key not found. Please set the GOOGLE_API_KEY environment variable.", file=sys.stderr)
        sys.exit(1)

    try:
        # Configure the API key
        genai.configure(api_key=api_key)
        
        # Create the model with the system prompt baked in
        model = genai.GenerativeModel(
            model_name='gemini-1.5-flash', # A good, fast model for this task
            system_instruction=SYSTEM_PROMPT
        )
        
        # Send the user's simple question to the configured model
        response = model.generate_content(user_prompt)
        
        # The model should return a clean JSON string, which we return
        return response.text
        
    except Exception as e:
        print(f"🛑 An error occurred: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    # Note: The Google library looks for GOOGLE_API_KEY by default
    api_key = os.getenv("GOOGLE_API_KEY") 

    if len(sys.argv) > 1:
        # The user's prompt is the simple, plain-english part
        user_query = " ".join(sys.argv[1:])
        
        # Get the JSON response from the LLM
        json_response_text = get_llm_response(user_query, api_key)
        
        # Print the raw JSON response. You can parse it later to make it pretty.
        print(json_response_text)

    else:
        print("💡 Welcome to B4D (Bash for Dummies)!", file=sys.stderr)
        print("Usage: ./b4d.py <your bash question in plain english>", file=sys.stderr)