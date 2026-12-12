"""Prep every image for the Ep.1 HyperFrames build: Flow art (watermark patched, 1920x1080 cover) and NASA photos
(blurred cover backdrop + rounded contain foreground). Output: <EP>/build/assets/. Names = short ids used in cosmic_build.py"""
import glob, os, sys, json
from PIL import Image, ImageFilter, ImageDraw
Image.MAX_IMAGE_PIXELS = None
EP = "output/new-explainer-channel/cosmic-history/ep01-the-997-problem"
OUT = f"{EP}/build/assets"; os.makedirs(OUT, exist_ok=True)
FLOW = {  # id -> filename prefix
 "bigbang":"Big_Bang_expanding","k218b":"Teal_ocean_world","reddwarf":"Small_red-orange","tele_a":"Space_telescope_floating_in_space_20261014061722",
 "tele_b":"Space_telescope_floating_in_space_20261014061734","kwheel":"Space_telescope_in_sunlight","rocket":"Retro_cartoon_rocket","venus":"Sulfuric_cloud_planet",
 "comet":"Comet_nucleus_with_gas_jet","probe":"Small_research_probe","shepherd":"Shepherd_boy","judge":"Judge_bench","astronomer":"Cartoon_astronomer",
 "cutaway":"Half-planet","molecule":"Glowing_molecule","prism":"Starlight_entering","tree":"Stylized_tree","gold":"Glowing_amber_gold","earth":"Earth_portrait",
 "galaxy":"Spiral_galaxy","ring":"Glowing_amber_ring","witness":"Cartoon_scientist_at_witness","transit":"Planet_crossing_amber","blink":"Cartoon_star_in_two",
 "magnifier":"Magnifier_searching","seven":"Planets_orbiting_red_star","alien":"Alien_world_ocean","wisp":"Alien_ocean_wave","venuscloud":"Venus_cloud_layer",
 "press":"Retro_cartoon_printing","stamp":"Giant_red_stamp","bell":"People_standing_on_bell","wolf":"Cartoon_grey_wolf","run":"Villagers_running","ignore":"Villagers_with_crossed",
 "dice":"Two_giant","mountain":"Climber","wave":"Glowing_wave_line","celebrate":"Scientists_celebrating","skeptic":"Cartoon_scientist_looking","papers":"Research_papers",
 "flask":"Glass_lab_flask","plankton":"Green_plankton","cometsun":"Comet_passing_small_sun","question":"Glowing_nebula","seedling":"Green_seedling"}
NASA = {"cliffs":"cosmic_cliffs","xdf":"hubble_xdf","bluemarble":"blue_marble","neptune":"neptune_voyager","sun":"sun_sdo","venusreal":"venus_mariner10",
 "trappist":"trappist1","trappistf":"trappist1f_surface","rosetta":"rosetta_comet","c67surf":"comet67p_surface","c67jets":"comet67p_jets","pale":"pale_blue_dot",
 "smacs":"webb_deep_field_smacs","pillars":"pillars_hubble","milkyart":"milky_way_artist","kep1649":"kepler1649c_redstar","redsun":"planets_red_sun","keplersc":"kepler_spacecraft"}
W, H = 1920, 1080
def cover(im, w, h):
    s = max(w/im.width, h/im.height); im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    x, y = (im.width-w)//2, (im.height-h)//2; return im.crop((x, y, x+w, y+h))
for k, pre in FLOW.items():
    f = [p for p in glob.glob(f"{EP}/flow_images/*.jpg") if os.path.basename(p).startswith(pre)]
    assert len(f) == 1, (k, f)
    im = Image.open(f[0]).convert("RGB")
    w, h = im.size  # patch the bottom-right generator sparkle with background texture from just left of it
    bw, bh = int(w*0.075), int(h*0.13); x0, y0 = w-bw-int(w*0.012), h-bh-int(h*0.012)
    patch = im.crop((x0-bw-8, y0, x0-8, y0+bh)); mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rectangle((6, 6, bw-6, bh-6), fill=255); mask = mask.filter(ImageFilter.GaussianBlur(10))
    im.paste(patch, (x0, y0), mask)
    cover(im, W, H).save(f"{OUT}/f_{k}.jpg", quality=93)
for k, nm in NASA.items():
    f = glob.glob(f"{EP}/nasa_images/{nm}.*"); assert len(f) == 1, (k, f)
    im = Image.open(f[0]).convert("RGB")
    if k == "venusreal": im = im.crop((0, 0, im.width // 2 - 20, im.height))
    bg = cover(im, 480, 270).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.LANCZOS)
    bg = Image.eval(bg, lambda v: int(v*0.42)); bg.save(f"{OUT}/n_{k}_bg.jpg", quality=88)
    s = min(1700/im.width, 860/im.height, 1.6)
    fg = im.resize((max(2, round(im.width*s)), max(2, round(im.height*s))), Image.LANCZOS); fg.save(f"{OUT}/n_{k}.jpg", quality=92)
    json.dump([fg.width, fg.height], open(f"{OUT}/n_{k}.json", "w"))
print("assets:", len(os.listdir(OUT)))
