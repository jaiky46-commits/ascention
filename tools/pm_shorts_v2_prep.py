"""Padmanabhaswamy Shorts v2 (Parthasarathy-standard narration): rewrite SHORTS.md sections, write short_specs.json, dump sentences."""
import json, re, os, shutil
B = "D:/Claude Project/Perumal/"
# per short: list of (first_line, last_line, kind, src) over the narration lines (CTA cues become one card at the end)
MAP = {
 "padmanabhaswamy-part1-short-1": [(0,0,"still",3),(1,1,"still",7),(2,2,"still",11),(3,3,"clip","C3"),(4,4,"still",13),(5,5,"still",9),(6,6,"still",10),(7,7,"still",30),(8,8,"still",1)],
 "padmanabhaswamy-part1-short-2": [(0,0,"still",19),(1,1,"still",14),(2,3,"still",15),(4,4,"still",16),(5,5,"still",17),(6,6,"still",21),(7,7,"still",18),(8,8,"still",20),(9,9,"still",12)],
 "padmanabhaswamy-part1-short-3": [(0,0,"still",26),(1,1,"still",8),(2,2,"still",23),(3,3,"still",24),(4,4,"still",25),(5,5,"still",4),(6,6,"clip","C1"),(7,7,"still",28),(8,8,"still",29),(9,9,"still",27)],
 "padmanabhaswamy-part2-short-1": [(0,0,"still",2),(1,1,"clip","C1"),(2,2,"still",4),(3,3,"still",6),(4,4,"still",7),(5,5,"still",8),(6,6,"still",9),(7,7,"still",11),(8,8,"still",3)],
 "padmanabhaswamy-part2-short-2": [(0,0,"still",19),(1,1,"still",20),(2,2,"still",21),(3,4,"still",29),(5,5,"still",22),(6,6,"still",23),(7,7,"still",16),(8,8,"still",17),(9,9,"still",18)],
 "padmanabhaswamy-part2-short-3": [(0,0,"still",8),(1,2,"still",24),(3,4,"still",25),(5,5,"still",13),(6,6,"still",30),(7,7,"still",27),(8,8,"still",26),(9,9,"still",28)],
}
CARD = {"padmanabhaswamy-part1-short-1":22,"padmanabhaswamy-part1-short-2":2,"padmanabhaswamy-part1-short-3":6,
        "padmanabhaswamy-part2-short-1":12,"padmanabhaswamy-part2-short-2":27,"padmanabhaswamy-part2-short-3":29}
FX=[(0.40,0.60),(0.5,0.5),(0.38,0.62),(0.30,0.70),(0.45,0.55),(0.35,0.65)]
specs, sents = {}, {}
for part in (1,2):
    sp = B+f"padmanabhaswamy-part{part}/SHORTS.md"
    src = open(sp,encoding="utf8").read()
    if not os.path.exists(sp+".bak_v1"): shutil.copy(sp, sp+".bak_v1")
    head, *secs = re.split(r"^## SHORT ", src, flags=re.M)
    out = [head.rstrip()+"\n\n(v2 2026-11-02: narration rewritten to SHORTS_NARRATION_STANDARD.md; each cue = one narration line; a picture may span several cues.)\n"]
    for n in (1,2,3):
        slug=f"padmanabhaswamy-part{part}-short-{n}"
        lines=[l for l in open(B+slug+"/NARRATION.md",encoding="utf8").read().splitlines()[1:] if l.strip()]
        title=secs[n-1].splitlines()[0]
        img=[None]*len(lines)
        spec=[]
        for k,(a,b,kind,s) in enumerate(MAP[slug]):
            for i in range(a,b+1): img[i]=(kind,s)
            if kind=="clip": spec.append([a,b,"clip",s,{"fx":0.5}])
            else: spec.append([a,b,"still",s,{"fx":list(FX[k%6]),"dir":1 if k%3!=1 else -1,**({"z":0.07} if k%3==1 else {})}])
        n_l=len(lines); 
        spec.append([n_l-2,n_l-1,"card",CARD[slug],{"fx":[0.5,0.5]}])
        for i in (n_l-2,n_l-1): img[i]=("card",CARD[slug])
        specs[slug]=spec
        out.append("## SHORT "+title+"\n\n"+"\n".join(f"- IMAGE {'clip '+x[1] if x[0]=='clip' else ('end card pm%d_%02d'%(part,x[1]) if x[0]=='card' else 'pm%d_%02d'%(part,x[1]))} | {l}" for x,l in zip(img,lines))+"\n")
        sents[slug]=lines
    open(sp,"w",encoding="utf8").write("\n".join(out))
json.dump(specs,open(B+"short_specs.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
def split(t):
    out,cur=[],[]
    for tok in t.split():
        cur.append(tok)
        if re.search(r"[.!?]['\"”’]*$",tok) and not tok.endswith("..."): out.append(" ".join(cur)); cur=[]
    if cur: out.append(" ".join(cur))
    return out
dump={s:[split(l) for l in ls] for s,ls in sents.items()}
json.dump(dump,open(B+"short_sentences.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
for s,v in dump.items(): print(s,[len(x) for x in v])
