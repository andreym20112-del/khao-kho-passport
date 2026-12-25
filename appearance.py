import json
import streamlit as st
import streamlit.components.v1 as components

DEFAULTS = {"sky_top":"#3f8fd2","sky_bottom":"#cdeeff","hill_far":"#7fb59a","hill_near":"#3d7f55",
    "page_bg":"#eef7f1","windmills":3,"spin":8,"font":"Mali","columns":2,"card_alpha":95,
    "hero_image":"","bg_image":"","join_button":"Start my passport","t_album":"My Album",
    "t_bonus":"Bonus Challenges","t_wall":"Class Wall","cert_title":"CERTIFIED TOUR GUIDE"}
PRESETS = {  # sky top, sky bottom, far hill, near hill, page, accent
    "Blue day": ("#3f8fd2","#cdeeff","#7fb59a","#3d7f55","#eef7f1","#2f8f5b"),
    "Misty sunrise": ("#6d6fb3","#ffd3b0","#a98fb0","#5b6e7a","#fdf3ee","#b4536b"),
    "Sunset": ("#4b3f8f","#ff9e6d","#8a5a83","#3f3a5f","#fff1e8","#c2562f"),
    "Cool season": ("#2b6f9e","#e8f6fb","#9cc4cf","#2f6d70","#eef8fa","#1f7a8c")}
COLORS = ["sky_top","sky_bottom","hill_far","hill_near","page_bg","accent"]
FONTS = ["Mali","Baloo 2","Nunito","System"]
TEXTS = {"camp_title":"Camp title","banner_text":"Welcome text","join_button":"Join button",
    "t_album":"Album tile","t_bonus":"Bonus tile","t_wall":"Wall tile","cert_title":"Certificate title"}

def preview(v, hero):
    img = f"url({json.dumps(hero)}) center/cover" if hero else f"linear-gradient({v['sky_top']},{v['sky_bottom']})"
    mills = "🌬️ " * v["windmills"]
    components.html(f"""<div style='max-width:360px;margin:auto;font-family:"{v['font']}",sans-serif;background:{v['page_bg']};border-radius:18px;overflow:hidden'>
<link href='https://fonts.googleapis.com/css2?family={v['font'].replace(' ','+')}:wght@600&display=swap' rel='stylesheet'>
<div style='height:150px;background:{img};position:relative;color:#fff;text-shadow:0 2px 6px #0008;padding:14px;font-size:22px'>{v['camp_title'].replace('<','&lt;')}<div>{mills}</div>
<div style='position:absolute;bottom:0;left:0;right:0;height:42px;background:{v['hill_near']};border-radius:60% 40% 0 0'></div></div>
<div style='padding:14px'><div style='background:{v['accent']};color:#fff;text-align:center;padding:10px;border-radius:{v['radius']}px'>{v['join_button'].replace('<','&lt;')}</div></div></div>""", height=240)

def render(cfg, sb, upload, resized):
    st.subheader("🎨 Appearance")
    for k in COLORS + list(TEXTS) + ["windmills","spin","font","columns","card_alpha","radius"]:
        st.session_state.setdefault("ap_"+k, cfg[k])
    a, b = st.columns([3,1])
    name = a.selectbox("Ready-made theme", list(PRESETS))
    if b.button("Use this theme"):
        for k, c in zip(COLORS, PRESETS[name]): st.session_state["ap_"+k] = c
    v = {}
    left, right = st.columns(2)
    with left:
        for k, label in zip(COLORS, ["Sky (top)","Sky (bottom)","Far mountain","Near mountain","Page background","Buttons"]):
            v[k] = st.color_picker(label, key="ap_"+k)
        for k, label, lo, hi in [("windmills","Windmills",0,3),("spin","Seconds per turn",3,20),("columns","Tiles per row",1,3),
                                 ("card_alpha","Card opacity %",70,100),("radius","Roundness",0,28)]:
            v[k] = st.slider(label, lo, hi, key="ap_"+k)
        v["font"] = st.selectbox("Font", FONTS, key="ap_font")
    with right:
        for k, label in TEXTS.items(): v[k] = st.text_input(label, key="ap_"+k)
        files = {"hero_image": st.file_uploader("Header photo", type=["jpg","jpeg","png"]),
                 "bg_image": st.file_uploader("Page background photo", type=["jpg","jpeg","png"])}
        remove = {k: st.checkbox(f"Remove {k.replace('_',' ')}") for k in files}
    preview(v, "" if remove["hero_image"] else cfg["hero_image"])
    st.caption("Approximate preview. New photos appear after publishing.")
    if st.button("Publish appearance", type="primary"):
        new = dict(v)
        for k, f in files.items():
            if remove[k]: new[k] = ""
            if f: new[k] = upload(resized(f, 1200), k+".jpg", "image/jpeg")
        sb.table("settings").upsert([{"key": k, "value": x} for k, x in new.items()]).execute()
        st.success("Published. Students see it when they reopen the app.")
