# Moving Ascension to a Mac

## What is in this repo
Code (run.py, pipeline/, tools/), briefs/, configs, fonts, assets/, small text outputs
(narration scripts, prompts, packs) from output/ and work/, and `claude-config/`
(Claude memory, agents, skills).

## What is NOT in this repo (too large for GitHub) - copy separately
Copy these from the Windows PC with an external drive or cloud storage:
- output/ (32 GB: finished videos, audio, images)
- work/ (17 GB: render cache)
- music/ (1.4 GB)
- models/ (1.9 GB: depth models; can also be re-downloaded)
- Anything on D:\Claude Project\ (series folders)

## Restore Claude config on the Mac
    mkdir -p ~/.claude/agents ~/.claude/skills
    cp -R claude-config/agents/. ~/.claude/agents/
    cp -R claude-config/skills/. ~/.claude/skills/
    # memory: Claude Code keys it by project path; after opening Claude in the
    # cloned folder, copy claude-config/memory/* into
    # ~/.claude/projects/<mangled-path-of-the-clone>/memory/

## Python environment
    brew install python@3.11 ffmpeg
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt

## Known Windows-specific things to fix
Scripts contain C:\Users\Radhika\... and D:\Claude Project\... paths, .cmd files and
PowerShell snippets. Ask Claude on the Mac to "port paths to Mac" after cloning.
Files are stored with LF line endings.
