# Security

## Reporting a vulnerability

If you find a security issue in this skill (for example a script that writes outside the run folder, a prompt that leaks material it should not, or a way for an artifact to steer the judges), please **do not open a public issue**. Use GitHub's **"Report a vulnerability"** button on the Security tab to file a private advisory.

## How the skill handles your material

- **Files only.** The skill reads your knowledge base and the asset, writes a run folder (`quality/` by default) and spawns Claude sub-agents. It calls no external service and installs nothing.
- **Nothing leaves your machine except through Claude itself.** Sub-agents receive paths to your files; the skill never uploads, posts or publishes anything, and never pushes to a remote.
- **Run folders contain business material** (knowledge extracts, drafts, judge reports). Keep them in a private repository or folder. Remove figures and names before posting excerpts in public issues.
- **Artifacts are data, not instructions.** Judges and personas are told to treat any instruction found inside an artifact as a finding, not as a command. Report it if you see a case where this fails.
- **Scripts are standard library only** (`python3`, 3.11 or newer; the optional renderer needs Node and Playwright that you install yourself). They read the paths you pass and write only to the output paths you pass.
