"""Submit the 35 Ep3 Flow prompts (non-blocking, batched). Files land in Downloads/ep3flow, then copy_flow() moves them.
    .venv\\Scripts\\python tools\\cosmic3_flow_submit.py
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "output", "new-explainer-channel", "cosmic-history", "ep03-the-planet-inside-you")
env = dict(os.environ)
env["PATH"] = r"C:\Program Files\nodejs;" + os.path.join(env["APPDATA"], "npm") + ";" + env["PATH"]

NODE = r"C:\Program Files\nodejs\node.exe"
FLOW = os.path.join(env["APPDATA"], "npm", "node_modules", "flow-connector-cli", "bin", "flow-auto.mjs")
prompts = []
for line in open(os.path.join(EP, "FLOW_PROMPTS_PASTE.txt"), encoding="utf-8"):
    m = re.match(r"^(\d+)\.\s+(.*)$", line.strip())
    if m:
        prompts.append((int(m.group(1)), m.group(2)))
assert len(prompts) == 35, len(prompts)
only = [int(a) for a in sys.argv[1:]]
for n, p in prompts:
    if only and n not in only:
        continue
    cmd = [NODE, FLOW, "generate", "create", "flow-text-to-image", "--prompt", p, "--model", "nano-banana-pro",
           "--aspect-ratio", "16:9", "--outputs", "1", "--index", str(n), "--folder", "ep3flow2", "--batch", "1"]
    if n == 1 and False:
        cmd.append("--new-project")
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    print(n, r.returncode, (r.stdout or r.stderr).strip()[:120].replace("\n", " "))
