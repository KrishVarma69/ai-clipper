# Working notes for Claude

## Power Through Time character style (standing rule from the channel owner)
Every animated character uses the **house stickman**: a white round head with a bold outline, a simple expressive face, dark stick limbs and white hands.
- **Dress each character for the story.** Choose clothes, hair, beard and headwear to fit the era, place and person.
- **Show factions through clothing colour**, not body colour.
- **Take the look only.** Never copy a specific existing character from a film, anime, game or show.
- **Reference:** `~/power-through-time-studio/STYLE.md`. The renderer is `engine/costume.js` and cast costumes go in `factions.json`.

## Direction (standing rules; details in STYLE.md)
- **Narration on by default:** local Chatterbox voice (primary), local Kokoro as the fallback, phonetic spellings for every name, checked with speech recognition.
- **Fights are never flat:** wind-up and impact, impact flashes, screen shake, camera tilts and push-ins, speed lines, arrow volleys, sword sparks and clangs, comic knock-backs. No gore.
- **End in the present day where it fits:** modern-dress visitors at the real site (photographer, tourists, selfies, local animals), tied back to the opening for the loop.

## Stickman engine location
The animation engine and its projects live in `~/power-through-time-studio`, its own git repo. Don't put them in this repo.

## Docs lookups (Context7)
`.mcp.json` registers the Context7 MCP server (read-only tools `resolve-library-id` and `query-docs`). Use it to check current APIs before writing code against FFmpeg, Playwright, FaceFusion, ONNX Runtime and similar libraries.
- The API key is never stored in this repo. It is a network secret on the cloud environment, which the proxy adds to requests to mcp.context7.com.
- Queries are sent to Upstash (Context7's maker). Never put private details, names or account data in a query.
