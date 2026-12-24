# Mesa — Recipe manager with a local AI assistant

Mesa is a Spanish-language recipe book for people who cook with what they have on hand. Search by ingredient, open a recipe, and ask how to adjust it for more guests or replace a missing ingredient. The assistant can suggest changes, but only the user can edit a saved recipe.

**Python · SQLite · JavaScript · HTML/CSS · Ollama**

![Mesa showing the recipe collection and a question about adapting tomato pasta for three people](preview.png)

## Run locally

Install [Python 3.10 or later](https://www.python.org/downloads/), download and extract the repository, and open a terminal in the folder containing `app.py`. The recipe manager uses only the Python standard library.

```sh
python app.py
```

On Windows, double-click `Iniciar.bat` instead. On macOS or Linux, use `python3 app.py` if needed. Mesa opens the browser and prints the local URL in the terminal. Keep the terminal open while cooking. Press Ctrl+C to stop the server.

On first launch, Mesa creates `mesa.db` with four recipes. Try searching for **tomate**, open **Preparación**, then use **Editar** to change a quantity. Refresh the page to see the saved change.

## Enable the optional assistant

1. Install and start [Ollama](https://ollama.com/download).
2. Run the command below once, or open `Preparar_IA.bat` on Windows. The initial model download requires internet access.
3. In Mesa, click **Comprobar conexión**. Select **Consultar IA** on the pasta card.

```sh
ollama pull qwen2.5:3b
```

Try asking **¿Cómo adapto esta receta para tres personas sin ajo?** Then ask **¿Qué puedo usar en lugar del tomate fresco?**

If the assistant is offline, check that Ollama is running on port 11434 and that `ollama list` includes the configured model. To use another installed model, set the `MESA_MODEL` environment variable before starting Mesa. The recipe collection remains available when Ollama is offline.

## How it works

- **Browser** — Vanilla JavaScript filters recipes by title, ingredient and category. Search ignores accents. The browser keeps the conversation in memory until the page reloads or the selected recipe changes.
- **Server** — Python serves the interface and JSON endpoints on the loopback address. It validates recipe fields and uses parameterized SQLite queries.
- **Chat** — The server builds a prompt from the selected recipe, the current question and up to three previous exchanges. It sends the prompt to the local Ollama service. The chat endpoint has no database write operation.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/recipes` | List recipes |
| POST | `/api/recipes` | Create a recipe |
| PUT | `/api/recipes/{id}` | Replace a recipe |
| DELETE | `/api/recipes/{id}` | Delete a recipe |
| GET | `/api/status` | Check model availability |
| POST | `/api/chat` | Ask a question with optional recipe context |

Send the `X-Mesa: 1` header for POST, PUT and DELETE. Recipe requests use JSON fields `title`, `category`, `ingredients` and `steps`. Chat requests accept a recipe ID or null and an array of alternating messages ending with a user question.

## Tests

```sh
python -m unittest -v
```

The tests run against a temporary database and a local HTTP server. They cover recipe creation, persistence, editing, deletion, invalid input, chat context and the offline response. Ollama responses are mocked, so the suite does not evaluate model quality.

## Scope and data

Mesa is a single-user desktop web app. It requires a running Python server and has no account system. Keep it on localhost. To back up a collection, stop Mesa and copy `mesa.db`. Git ignores the database and local environment files.
