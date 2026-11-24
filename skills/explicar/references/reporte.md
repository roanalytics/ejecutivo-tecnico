# Progress report ("en qué vamos")

The user asks this after long stretches of work. They want to know where the time and tokens went, especially review, validation and repair rounds.

## Measure first

```bash
python3 -I <skill>/scripts/tiempo.py            # newest transcript of the current directory
python3 -I <skill>/scripts/tiempo.py <file.jsonl> --since 2026-11-24T16:00:00Z --json
```

Each row covers one operator prompt:
- minutes the agent worked; operator idle time and the wait for their answers are excluded;
- output tokens;
- new input tokens;
- cache reads;
- subagents launched and the tokens they reported;
- tool calls by kind.

Group consecutive rows into phases by goal: planning, building, tests, review, repair, research. Call out review and repair rounds explicitly. Never estimate a number the script can measure.

## Format (chat)

1. **Necesito de ti**: only when something blocks, as the first line.
2. **En qué se fue el tiempo**: a table with Fase, Minutos, Tokens and Subagentes, plus one line naming the most expensive phase and whether it paid off.
3. **Desde tu último mensaje**: 2 to 4 bullets on what changed.
4. **Estado del plan**: done, in progress and pending.
5. **Qué falta**: concrete remaining items.
6. **Siguiente paso y por qué**: one short paragraph that also judges the process honestly, for example "revisé de más".
7. **Recomendación para ir más rápido**: one or two moves.
8. **Opciones**: 2 or 3 options through AskUserQuestion that unblock you or let them decide. Ask once and stop.

When the report benefits from a chart, the page template has a "En qué se fue el tiempo" section: horizontal bars of minutes by phase, the cost on the right, and each row opening its detail.
