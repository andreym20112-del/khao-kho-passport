import base64, io
import streamlit as st
import streamlit.components.v1 as components

DEFAULTS = {"sky_top":"#3f8fd2","sky_bottom":"#cdeeff","hill_far":"#7fb59a","hill_near":"#3d7f55",
    "page_bg":"#eef7f1","windmills":3,"spin":8,"font":"Mali","columns":2,"card_alpha":95,
    "hero_image":"","bg_image":"","join_button":"Start my passport","t_album":"My Album",
    "t_bonus":"Bonus Challenges","t_wall":"Class Wall","cert_title":"CERTIFIED TOUR GUIDE",
    "bg_mode":"Color","page_bg2":"#ffffff","bg_veil":20,"art_on_photo":True,
    "hills_image":"","windmill_image":"","icon_album":"","icon_bonus":"","icon_wall":""}
PRESETS = {  # sky top, sky bottom, far hill, near hill, page, accent
    "Blue day": ("#3f8fd2","#cdeeff","#7fb59a","#3d7f55","#eef7f1","#2f8f5b"),
    "Misty sunrise": ("#6d6fb3","#ffd3b0","#a98fb0","#5b6e7a","#fdf3ee","#b4536b"),
    "Sunset": ("#4b3f8f","#ff9e6d","#8a5a83","#3f3a5f","#fff1e8","#c2562f"),
    "Cool season": ("#2b6f9e","#e8f6fb","#9cc4cf","#2f6d70","#eef8fa","#1f7a8c")}
COLORS = ["sky_top","sky_bottom","hill_far","hill_near","page_bg","accent"]
FONTS = ["Mali","Baloo 2","Nunito","System"]
TEXTS = {"camp_title":"Camp title","banner_text":"Welcome text","join_button":"Join button",
    "t_album":"Album tile","t_bonus":"Bonus tile","t_wall":"Wall tile","cert_title":"Certificate title"}

# key: (label, max size, keep transparency)
IMAGES = {"hero_image":("Header photo",1200,False),"hills_image":("Mountains (transparent PNG, wide)",1000,True),
    "windmill_image":("Windmill (transparent PNG)",300,True),"icon_album":("Album tile icon",300,True),
    "icon_bonus":("Bonus tile icon",300,True),"icon_wall":("Wall tile icon",300,True),"bg_image":("Page background image",1400,False)}

def uri(data, mime):
    return f"data:{mime};base64," + base64.b64encode(data).decode()

def preview(v, img):
    esc = lambda t: t.replace("<","&lt;")
    page = v["page_bg"]
    if v["bg_mode"] == "Gradient": page = f"linear-gradient({v['page_bg']},{v['page_bg2']})"
    if v["bg_mode"] == "Image" and img["bg_image"]:
        veil = f"rgba(255,255,255,{v['bg_veil']/100})"
        page = f"linear-gradient({veil},{veil}),url('{img['bg_image']}') center/cover"
    sky = f"url('{img['hero_image']}') center/cover" if img["hero_image"] else f"linear-gradient({v['sky_top']},{v['sky_bottom']})"
    art = ""
    if v["art_on_photo"] or not img["hero_image"]:
        mill = f"<img src='{img['windmill_image']}' height=70>" if img["windmill_image"] else "🌬️"
        hills = (f"<img src='{img['hills_image']}' style='width:100%;display:block'>" if img["hills_image"]
                 else f"<div style='height:40px;background:{v['hill_near']};border-radius:60% 40% 0 0'></div>")
        art = f"<div style='position:absolute;bottom:0;left:0;right:0'><div style='text-align:right'>{mill*v['windmills']}</div>{hills}</div>"
    icons = "".join(f"<div style='flex:1;background:#fff;border-radius:{v['radius']}px;padding:8px;text-align:center'>"
        + (f"<img src='{img[k]}' height=40>" if img[k] else e) + "</div>" for k,e in [("icon_album","🎞️"),("icon_bonus","⭐"),("icon_wall","🧱")])
    components.html(f"""<div style='max-width:360px;margin:auto;font-family:sans-serif;background:{page};border-radius:18px;padding:10px'>
<div style='height:170px;background:{sky};position:relative;overflow:hidden;border-radius:14px;color:#fff;text-shadow:0 2px 6px #0008;font-size:22px'><div style='padding:12px'>{esc(v['camp_title'])}</div>{art}</div>
<div style='display:flex;gap:6px;margin:10px 0'>{icons}</div>
<div style='background:{v['accent']};color:#fff;text-align:center;padding:10px;border-radius:{v['radius']}px'>{esc(v['join_button'])}</div></div>""", height=340)

def render(cfg, sb, upload, resized):
    st.subheader("🎨 Appearance")
    if st.session_state.pop("ap_done", False): st.success("Published. Students see it when they reload the app.")
    for k in COLORS + list(TEXTS) + ["windmills","spin","font","columns","card_alpha","radius","bg_mode","page_bg2","bg_veil","art_on_photo"]:
        st.session_state.setdefault("ap_"+k, cfg[k])
    a, b = st.columns([3,1])
    name = a.selectbox("Ready-made theme", list(PRESETS))
    if b.button("Use this theme"):
        for k, c in zip(COLORS, PRESETS[name]): st.session_state["ap_"+k] = c
    v, files, remove = {}, {}, {}
    def image(k):
        label = IMAGES[k][0]
        files[k] = st.file_uploader(label, type=["jpg","jpeg","png","webp"], key="up_"+k)
        remove[k] = bool(cfg[k]) and st.checkbox("Remove current: "+label, key="rm_"+k)
        if cfg[k] and not files[k]: st.image(cfg[k], width=120)
    def color(k, label): v[k] = st.color_picker(label, key="ap_"+k)
    def slider(k, label, lo, hi): v[k] = st.slider(label, lo, hi, key="ap_"+k)
    t1, t2, t3, t4 = st.tabs(["Page background","Header & icons","Colors & style","Texts"])
    with t1:
        v["bg_mode"] = st.radio("Background type", ["Color","Gradient","Image"], key="ap_bg_mode", horizontal=True)
        color("page_bg", "Background color (top color for gradient)")
        color("page_bg2", "Gradient bottom color")
        image("bg_image")
        slider("bg_veil", "Lighten the background image %", 0, 80)
    with t2:
        for k in list(IMAGES)[:-1]: image(k)
        v["art_on_photo"] = st.checkbox("Show mountains and windmills over the header photo", key="ap_art_on_photo")
        slider("windmills", "Windmills", 0, 3); slider("spin", "Seconds per turn", 3, 20)
    with t3:
        for k, label in zip(COLORS[:4]+["accent"], ["Sky (top)","Sky (bottom)","Far mountain","Near mountain","Buttons"]): color(k, label)
        v["font"] = st.selectbox("Font", FONTS, key="ap_font")
        slider("columns","Tiles per row",1,3); slider("card_alpha","Card opacity %",70,100); slider("radius","Roundness",0,28)
    with t4:
        for k, label in TEXTS.items(): v[k] = st.text_input(label, key="ap_"+k)
    try:
        data = {}
        for k, f in files.items():
            if f:
                _, size, png = IMAGES[k]; f.seek(0)
                data[k] = (resized(f, size, png=png), "image/png" if png else "image/jpeg", ".png" if png else ".jpg")
    except Exception as e:
        st.error(f"That image could not be read ({e}). Try a JPG or PNG."); return
    preview(v, {k: uri(*data[k][:2]) if k in data else ("" if remove[k] else cfg[k]) for k in IMAGES})
    if st.button("Publish appearance", type="primary"):
        new = dict(v)
        try:
            for k in IMAGES:
                if remove[k]: new[k] = ""
                if k in data: new[k] = upload(data[k][0], k+data[k][2], data[k][1])
            sb.table("settings").upsert([{"key": k, "value": x} for k, x in new.items()]).execute()
        except Exception as e:
            st.error(f"Could not publish: {e}"); return
        st.session_state.ap_done = True; st.rerun()
