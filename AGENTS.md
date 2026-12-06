# AGENTS.md — Rules for this project

1. Never modify anything in `data/raw/`.
2. After every filter, merge or drop, print the number of rows and the reason.
3. Every number in a write-up must come from a file in `results/`; name the script that made it.
4. Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make.
5. Fix random seeds, and log the prompt, output and model name of every model call.
6. No causal claims unless the design supports them. Say "I am not sure" when uncertain.
7. Explain the statistical methods used and flag assumptions that require verification.
8. Keep a record of identified mistakes and corrections in `mistakes.md`.
