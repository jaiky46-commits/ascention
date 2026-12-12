"""Sort Downloads/ep3flow into verified (named by the prompt they truly match) and extras.
Mapping verified by eye 2026-10-22: file number -> prompt number it really shows."""
import glob, os, re, shutil
D = os.path.join(os.environ["USERPROFILE"], "Downloads", "ep3flow")
EP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "new-explainer-channel",
                  "cosmic-history", "ep03-the-planet-inside-you")
V = os.path.join(EP, "flow_images"); X = os.path.join(EP, "flow_extras")
os.makedirs(V, exist_ok=True); os.makedirs(X, exist_ok=True)
GOOD = {1: 1, 2: 2, 4: 4, 6: 6, 8: 8, 9: 7, 10: 10, 13: 13, 14: 14, 16: 16, 18: 18, 20: 20, 22: 22, 24: 24,
        26: 26, 28: 28, 30: 30, 32: 32, 34: 34}
for f in glob.glob(os.path.join(D, "*.webp")):
    n = int(re.match(r"(\d+)", os.path.basename(f)).group(1))
    slug = re.sub(r"^\d+ - ", "", os.path.basename(f))
    if n in GOOD:
        shutil.copy2(f, os.path.join(V, "%02d_%s" % (GOOD[n], slug)))
    else:
        shutil.copy2(f, os.path.join(X, "extra_%02d_%s" % (n, slug)))
print(len(os.listdir(V)), "verified,", len(os.listdir(X)), "extras")
