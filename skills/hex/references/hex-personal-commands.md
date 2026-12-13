# Hex personal transformations

Upstream skill: hex-personal-commands from anomalyco/hex. Licence: MIT. Provenance and porting edits are recorded in NOTICE.md beside SKILL.md in this skill directory. This file is a reference for the merged hex skill, not a separately discoverable skill.

Use this reference when the user wants to add or change custom text transformations for the Hex voice app, in the personal commands workspace under the user config directory for Hex, conventionally ~/.config/hex/hex.config.ts.

This reference targets current Hex. Older Hex releases use an older personal-commands runtime with a different matching upstream skill; see NOTICE.md for the upstream repository and do not apply this reference blindly to an older build.

Hex runs ~/.config/hex/hex.config.ts itself, in an embedded JavaScript engine. There is no package to install and no build step.

1. Check for ~/.config/hex/hex.config.ts (or hex.config.js). If it is missing, ask the user to open Hex Modes pane and choose Create Config, or run hex commands init if the hex CLI is available.
2. Read ~/.config/hex/AGENTS.md for the current API and limits, and hex.d.ts for exact types. Hex owns both and rewrites them; do not edit them.
3. Edit only the config and files it imports. Scripts are plain TypeScript or JavaScript: they can import @hex/commands and files in the folder, not npm packages, Effect, or Node APIs, and they have no filesystem, network, or timer access. Enums, namespaces, and constructor parameter properties are rejected.
4. Use defineHexConfig from @hex/commands and declare pure transformations entries ({ id, name, description?, transform(text, context) }).
5. Transformations must be selected in the mode Transformations section. They run after mode corrections and optional AI rewriting, not for meetings.
6. Run hex commands check after editing. It loads the config as Hex does and prints what it registers or the error with file, line, and column. Optionally type-check with the TypeScript compiler if one is available in ~/.config/hex. A running Hex reloads the config on save and shows load errors in Modes Transformations section. If hex reports commands check as an unrecognised subcommand, stop: the user is on an older Hex with an older runtime. Tell them the config cannot be checked this way on that build, point them at the matching upstream documentation for their version or an upgrade if they ask for one, and do not present an unchecked edit as verified.

Completion criterion: the requested behaviour is represented in the config, hex commands check succeeds (or, without the CLI, the reload succeeded in Hex), and any verification gap is reported.