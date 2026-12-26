---
url: https://skillnest.dev/skills/anyone3d/
title: "Anyone3D: Portrait to Editable 3D Head in Blender"
description: "Anyone3D is an agent skill that turns one portrait into a 3D head with an editable facial rig and expression shape keys in Blender. Install and how it works."
h1: "Anyone3D: Portrait to 3D Head with Facial Rig, for Coding Agents"
repo: "CharlieDreemur/Anyone3D"
---

# Anyone3D: Portrait to 3D Head with Facial Rig, for Coding Agents

## What it does
Anyone3D is a pipeline for coding agents that turns a single portrait into a 3D head with an editable facial rig in Blender: real geometry, shape keys for expressions such as smile, open, blink, frown and sad, and continuous expression control. It generates an expression sheet with an image model, then builds and checks the head in Blender. Needs Blender and Python.

## Features
* **Real geometry,** not a flat image: a head you can pose and render inside Blender.
* **Editable shape keys:** smile, open, blink, frown and sad, with continuous expressions.
* **How it works:** the agent generates an expression sheet with an image model, then builds and checks the head in Blender.
* **Demo scenes:** the Sam showcase opens in Blender 4.5 LTS or 5.2 LTS without installing the skill.

## Install
```bash
git clone https://github.com/CharlieDreemur/Anyone3D.git "$HOME/.codex/skills/anyone3d"
python -m pip install -r requirements.txt
```
Commands are copied from the project's README (CharlieDreemur/Anyone3D); check it before you run them, and read the safety scan on this page first.

## Example prompts
* `Turn this portrait into a rigged 3D head in Blender`
* `Add a blink and a smile to the head`

## FAQ
**What does Anyone3D need?**  
Blender on your PATH (or the BLENDER variable), Python and the packages in requirements.txt.

**Which agents can use it?**  
Coding agents that read SKILL.md skills; the README's example installs it into the Codex skills folder.

## Related
[Cinematic City](/skills/cinematic-city-blender/) · [Blender skills](/skills/blender-skills/)
