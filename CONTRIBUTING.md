# Contributing

Thank you for helping. Corrections, clearer wording, new harness notes and reports of agents ignoring a skill are all useful.

## Reporting that a skill did not work

Please include the harness and model, the skill, your request, what the agent did and what you expected. Remove private names and secrets first.

## Changing a skill

1. Describe the failure you want to prevent. If possible, show an agent making the mistake **without** your change.
2. Make the smallest change that prevents it.
3. Try the same request again in a new session, and say in the pull request what happened.

Style: plain words, short sentences, instructions that can be checked, invented examples. Keep a `SKILL.md` well under 500 lines, and put long lists in `references/`. The structural rules are in [AGENTS.md](AGENTS.md).

## Changing a tool

Tools use only the standard library. Add a test with a faulty case and a corrected twin.

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

## Confidentiality

Do not submit material from an employer, client or private project, even with the name removed, unless you may share it.

Contributions made with AI are welcome. You are responsible for having checked them. Contributions are licensed under the [MIT license](LICENSE).
