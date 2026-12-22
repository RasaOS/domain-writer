# Shape: hybrid

`rasa.domain.writer` is a **hybrid** Element (`rasa.shape_pattern: "hybrid"`).

**Toolkit half** (0.3.x and before): craft skills in `content/skills/`, gate
rules in `content/rules/`, subagents in `content/agents/`. These teach an agent
how to write inside a project and install under `.claude/` (skills also mirrored
to `.agents/skills/` by rasa.core's `bin/init`) and `.rasa/rules/domain-writer/`.

**Structure half** (0.4.0 onward): the things rasa.core validates as
structure, not text — the tighten flow (`content/flows/`), the ruling, version
and continuity-sheet stamp models (`content/stamps/`), the deterministic
`writer-*` functions (`content/functions/`) and the crew cards
(`content/crew/`). Each lands with `rasa new …` inside this repo, which
registers its own `element.files[]` entry pointing at
`.rasa/<kind>/domain-writer/` (crew cards at `.claude/crew/`).

Why not plain toolkit: a toolkit ships only prose that tells an agent what to
do. Flows, stamps and functions are checked by `rasa check --element`, run by
`rasa flow` and `rasa fn`, and read by hooks; shipping them means the domain
has structure of its own. Why not plain structure: the craft lives in the
skills and rules and would be meaningless without them.

Project values (titles, caps, benchmark paths, the period file) never live in
this Element. They belong to the project-owned writer config at
`.rasa/local/writer.json`; the Element reads it and refuses to guess.

rasa.core's `bin/init` ignores `scaffold.directories` and `requires`: a skill
that needs a folder creates it on demand, and every skill refuses to run in a
project without rasa.core installed.
