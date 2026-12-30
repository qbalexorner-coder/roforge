# RoForge

### AI-assisted Roblox development for Claude Code.

RoForge is a comprehensive Claude Code skill designed to help developers create, improve, debug, and optimize Roblox experiences.

From initial concepts to detailed environments and complex gameplay systems, RoForge provides Claude with specialized Roblox development instructions, reusable templates, and structured workflows.

---

## Features

### Programming
- Advanced Luau development
- Modular game architecture
- Automated code inspection
- Multiplayer systems
- Data persistence
- Performance optimization
- Debugging and error detection

### Environment Design
- Detailed map creation
- Terrain and environmental design
- Lighting and atmosphere
- Asset placement
- Environmental storytelling
- Map quality inspections

### Visual Development
- Blender modeling workflows
- Figma UI design guidance
- Responsive mobile interfaces
- Animation and camera systems
- Particle effects and visual polish

### Project Management
- Optional persistent project memory
- Specialized agent instructions
- Development planning
- Project analysis
- Structured testing workflows

---

## Included

| Resource | Amount |
|----------|--------|
| Luau Templates | 47 |
| Development Workflows | 15 |
| Game Genres | 12 |
| Total Package Files | 257 |

---

## Installation

### Requirements

- Claude Code
- Roblox Studio for game development
- Python 3.11+ for optional Python utilities

Additional tools such as Blender, Figma, Rojo, and MCP integrations are optional and require separate setup.

### Step 1 — Download RoForge

[Download RoForge v0.1.0](https://github.com/qbalexorner-coder/roforge/raw/refs/heads/main/roforge-v0.1.0.zip)

Extract the downloaded ZIP file.

Inside, you will find a folder named `roforge`.

### Step 2 — Install on Windows

1. Press Windows + R.
2. Enter `%USERPROFILE%` and press Enter.
3. Open or create a folder named `.claude`.
4. Inside `.claude`, open or create a folder named `skills`.
5. Copy the extracted `roforge` folder into `skills`.

Your final installation should look like this:

```text
C:\Users\YourUsername\.claude\skills\roforge\SKILL.md
```

Make sure you haven't accidentally created an additional nested roforge folder.

### Step 3 — Install on macOS or Linux

Copy the extracted `roforge` folder into:

```text
~/.claude/skills/
```

The final skill location should be:

```text
~/.claude/skills/roforge/SKILL.md
```

### Step 4 — Activate RoForge

Restart Claude Code and enter:

```text
/roforge
```

If RoForge appears in the available skills, installation was successful.

---

## Getting Started

Try asking Claude to perform any of the following tasks.

### Create a Game

> Use RoForge to design and develop an original multiplayer Roblox tycoon with progression, upgrades, and persistent player data.

### Improve a Map

> Use RoForge to analyze my existing map and improve its atmosphere, environmental detail, lighting, and layout.

### Debug a Project

> Use RoForge to inspect my Roblox project for errors, inefficient scripts, memory leaks, and multiplayer issues.

### Create UI

> Use RoForge to design a polished, responsive interface compatible with desktop, mobile, and console.

### Optimize Performance

> Use RoForge to identify performance bottlenecks and recommend improvements while preserving visual quality.

---

## Supported Integrations

| Integration | Purpose |
|-------------|---------|
| Roblox Studio | Game development and testing |
| Roblox Studio MCP | Connected Studio interaction |
| Blender | 3D modeling and asset creation |
| Figma | Interface design |
| Rojo | Project synchronization |
| Claude Code | AI-assisted development |

External integrations must be installed and connected separately. RoForge does not automatically provide access to these applications.

---

## Troubleshooting

### Claude cannot find RoForge

- Restart Claude Code.
- Confirm that SKILL.md exists inside the roforge folder.
- Check for accidentally nested folders.
- Verify that the ZIP was extracted.

### Claude cannot interact with Roblox Studio

Ensure your Roblox Studio MCP integration is installed, running, and connected to Claude Code.

### Updating RoForge

Download the latest release and follow the update instructions included in `docs/INSTALLATION.md`.

Back up any custom modifications before updating.

---

## Development Status

**Current Version — v0.1.0**

RoForge is currently in early development.

Offline validation has been completed. Live testing across Claude Code, Roblox Studio, Blender, Figma, and physical devices remains in progress.

Please report bugs and suggestions through GitHub Issues.

---

## Contributing

Contributions, improvements, bug reports, and feature suggestions are welcome.

If you find RoForge useful, consider starring the repository.

---

## License

Distributed under the MIT License.

---

Developed by [qbalexorner-coder](https://github.com/qbalexorner-coder)
