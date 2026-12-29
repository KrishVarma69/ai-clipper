# Hooks: open mid-incident

1. Frame 0 is the glitch already breaking the screen. No logo, no intro.
2. The first sentence says **you** and drops the viewer into the moment.
3. No greeting, no "today we're looking at", no game history first.

Opening formulas:
- "You keep walking, and the world starts tearing apart."
- "You just [did the thing], and the game breaks."
- "You were never supposed to see this [room/level/file]."

Ending: hard cut on the payoff. No question, no sign-off.

```yaml
hook_max_seconds: 2.0
banned_openers: ["in ", "it was", "back in", "welcome", "hey guys", "what's up", "today",
  "have you ever", "did you know", "so ", "in this video", "let's talk", "this is the story"]
banned_endings: ["what would you do", "comment below", "let me know", "follow for more",
  "like and subscribe", "subscribe", "follow for part", "drop a comment", "tell me in", "part 2"]
```
