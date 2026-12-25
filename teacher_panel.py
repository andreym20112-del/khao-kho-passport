import io, re, time, zipfile
import streamlit as st, pandas as pd
from PIL import Image
from supabase import create_client

st.set_page_config(page_title="Khao Kho Teacher Panel", page_icon="🌬️", layout="wide")
DEFAULTS = {"camp_title":"Khao Kho Explorer Passport","banner_text":"Welcome, explorer!","banner_image":"",
            "accent":"#2f8f5b","album_title":"My Khao Kho Album","album_outro":"Thank you for watching!",
            "required_stamps":6,"show_leaderboard":True,"dash_metrics":True,"dash_chart":True,"dash_table":True,"stamp_text":"KHAO KHO 2026","stamp_image":"","accent2":"","stamp_color":"","radius":12}

@st.cache_resource
def db():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_SERVICE_KEY"])
sb = db()

def settings():
    d = dict(DEFAULTS)
    for r in sb.table("settings").select("key,value").execute().data:
        d[r["key"]] = r["value"]
    return d

CATS = sb.table("categories").select("*").order("sort").order("id").execute().data
ITEMS = {c["id"]: ("⭐ " if c["kind"] == "bonus" else "") + c["title"] for c in CATS if c["active"]}
MAIN = [c["id"] for c in CATS if c["active"] and c["kind"] == "main"]

def resized(file, size, png=False):
    im = Image.open(file)
    im.thumbnail((size, size))
    buf = io.BytesIO()
    if png: im.convert("RGBA").save(buf, "PNG")
    else: im.convert("RGB").save(buf, "JPEG", quality=80)
    return buf.getvalue()

def upload(data, name, mime):
    path = f"admin/{name}-{int(time.time())}"
    sb.storage.from_("wall").upload(path, data, {"content-type": mime})
    return sb.storage.from_("wall").get_public_url(path)

if not st.session_state.get("ok"):
    pw = st.text_input("Teacher password", type="password")
    if pw and pw == st.secrets["TEACHER_PASSWORD"]:
        st.session_state.ok = True; st.rerun()
    st.stop()

teacher = st.sidebar.text_input("Your name (teacher)", value=st.session_state.get("t", ""))
st.session_state.t = teacher
apw = st.sidebar.text_input("Admin password (optional)", type="password")
is_admin = bool(apw) and apw == st.secrets.get("ADMIN_PASSWORD", None)

st.title("🌬️ Khao Kho Teacher Panel")
names = ["✅ Stamp", "📊 Progress", "🧱 Wall moderation"] + ["🖼 Album gallery"] + (["🛠 Admin"] if is_admin else [])
tabs = st.tabs(names)

with tabs[0]:
    code = st.text_input("Student code (5 digits)", max_chars=5)
    if code:
        r = sb.table("students").select("*").eq("code", code.strip()).execute().data
        if not r:
            st.error("No student with that code.")
        else:
            s = r[0]
            st.subheader(f"{s['name']}  ·  {s['team'] or '-'}")
            have = {x["item_id"] for x in sb.table("stamps").select("item_id").eq("student_id", s["id"]).execute().data}
            ents = sb.table("entries").select("item_id,image_path,sentence,created_at").eq("student_id", s["id"]).order("created_at", desc=True).execute().data
            latest = {}
            for e in ents: latest.setdefault(e["item_id"], e)
            cols = st.columns(4)
            for i, (k, label) in enumerate(ITEMS.items()):
                with cols[i % 4]:
                    e = latest.get(k)
                    if e:
                        st.image(sb.storage.from_("wall").get_public_url(e["image_path"]), width=150)
                        st.caption(e["sentence"] or "(no sentence)")
                    if k in have:
                        st.success(f"✔ {label}")
                        if st.button("Undo", key="u" + k):
                            sb.table("stamps").delete().eq("student_id", s["id"]).eq("item_id", k).execute(); st.rerun()
                    elif st.button(f"Stamp {label}", key="s" + k, disabled=not teacher):
                        sb.table("stamps").upsert({"student_id": s["id"], "item_id": k, "teacher": teacher}).execute(); st.rerun()
            if not teacher:
                st.info("Write your name in the sidebar to enable stamping.")

with tabs[1]:
    @st.fragment(run_every="5s")
    def progress():
        cfg = settings()
        stu = pd.DataFrame(sb.table("students").select("id,name,team,code").execute().data)
        stp = pd.DataFrame(sb.table("stamps").select("student_id,item_id").execute().data)
        if stu.empty:
            st.info("No students yet."); return
        if stp.empty: stp = pd.DataFrame(columns=["student_id", "item_id"])
        stu["stamps"] = stu["id"].map(stp[stp.item_id.isin(MAIN)].groupby("student_id").size()).fillna(0).astype(int)
        stu["bonus"] = stu["id"].map(stp[~stp.item_id.isin(MAIN)].groupby("student_id").size()).fillna(0).astype(int)
        if cfg["dash_metrics"]:
            c1, c2, c3 = st.columns(3)
            c1.metric("Students", len(stu))
            c2.metric("Certificate ready", int((stu.stamps >= int(cfg["required_stamps"])).sum()))
            c3.metric("Total stamps", int(stu.stamps.sum()))
        if cfg["dash_chart"]:
            st.bar_chart(stu.groupby("team")[["stamps", "bonus"]].sum())
        if cfg["dash_table"]:
            st.dataframe(stu.sort_values("stamps", ascending=False)[["name", "team", "code", "stamps", "bonus"]],
                         use_container_width=True, hide_index=True)
    progress()

with tabs[2]:
    @st.fragment(run_every="8s")
    def wall():
        posts = sb.table("posts").select("*, students(name,team)").eq("approved", False).order("created_at").execute().data
        st.write(f"**{len(posts)} pending**")
        for p in posts:
            url = sb.storage.from_("wall").get_public_url(p["image_path"])
            a, b = st.columns([1, 2])
            a.image(url, width=220)
            b.write(f"**{p['students']['name']}** ({p['students']['team']})"); b.write(p["caption"] or "")
            if b.button("✅ Approve", key="a" + p["id"]):
                sb.table("posts").update({"approved": True}).eq("id", p["id"]).execute(); st.rerun()
            if b.button("🗑 Delete", key="d" + p["id"]):
                sb.storage.from_("wall").remove([p["image_path"]])
                sb.table("posts").delete().eq("id", p["id"]).execute(); st.rerun()
    wall()

with tabs[3]:
    stu = sb.table("students").select("id,name,team,code").order("name").execute().data
    ents = sb.table("entries").select("student_id,item_id,image_path,sentence,created_at").order("created_at", desc=True).limit(3000).execute().data
    stp = sb.table("stamps").select("student_id,item_id").execute().data
    stamped = {(x["student_id"], x["item_id"]) for x in stp}
    by_id = {x["id"]: x for x in stu}
    latest = {}
    for e in ents: latest.setdefault((e["student_id"], e["item_id"]), e)
    f1, f2, f3, f4 = st.columns(4)
    team = f1.selectbox("Team", ["All"] + sorted({x["team"] for x in stu if x["team"]}))
    who = f2.selectbox("Student", ["All"] + [x["name"] for x in stu])
    cat = f3.selectbox("Mission", ["All"] + list(ITEMS), format_func=lambda k: k if k == "All" else ITEMS[k])
    only = f4.checkbox("Only stamped")
    rows = []
    for (sid, item), e in latest.items():
        s = by_id.get(sid)
        if not s: continue
        if team != "All" and s["team"] != team: continue
        if who != "All" and s["name"] != who: continue
        if cat != "All" and item != cat: continue
        if only and (sid, item) not in stamped: continue
        rows.append((e, s))
    rows.sort(key=lambda r: (r[1]["team"], r[1]["name"], r[0]["item_id"]))
    st.write(f"**{len(rows)} photos**" + (" (showing the first 60)" if len(rows) > 60 else ""))
    cols = st.columns(4)
    for i, (e, s) in enumerate(rows[:60]):
        with cols[i % 4]:
            st.image(sb.storage.from_("wall").get_public_url(e["image_path"]), use_container_width=True)
            ok = "✔ " if (s["id"], e["item_id"]) in stamped else ""
            st.caption(f"{ok}**{s['name']}** · {s['team']} · {ITEMS.get(e['item_id'], e['item_id'])}")
            st.write(e["sentence"] or "")
    if rows and st.button("📦 Prepare ZIP of these photos (max 300)"):
        safe = lambda x: re.sub(r"[^A-Za-z0-9_-]+", "_", x or "x")
        buf = io.BytesIO(); lines = []
        with zipfile.ZipFile(buf, "w") as z:
            for e, s in rows[:300]:
                try:
                    z.writestr(f"{safe(s['team'])}/{safe(s['name'])}/{e['item_id']}.jpg", sb.storage.from_("wall").download(e["image_path"]))
                    lines.append(f"{s['team']} | {s['name']} | {e['item_id']} | {e['sentence']}")
                except Exception:
                    pass
            z.writestr("sentences.txt", "\n".join(lines))
        st.download_button("⬇ Download ZIP", buf.getvalue(), "khao-kho-photos.zip", "application/zip")

if is_admin:
    with tabs[4]:
        cfg = settings()
        st.subheader("Teams")
        teams = sb.table("teams").select("*").order("sort").order("name").execute().data
        st.write(", ".join(t["name"] for t in teams) or "No teams yet.")
        c1, c2 = st.columns(2)
        with c1.form("addteam", clear_on_submit=True):
            nm = st.text_input("New team name")
            if st.form_submit_button("Add team") and nm.strip():
                sb.table("teams").insert({"name": nm.strip(), "sort": len(teams) + 1}).execute(); st.rerun()
        with c2:
            d = st.selectbox("Remove team", [""] + [t["name"] for t in teams])
            if d and st.button(f"Remove {d}"):
                sb.table("teams").delete().eq("name", d).execute(); st.rerun()
            st.caption("Students already in a removed team keep their team name.")

        st.subheader("Missions, photos and vocabulary")
        opts = ["➕ New"] + [f"{c['title']} ({c['id']})" for c in CATS]
        sel = st.selectbox("Edit", opts)
        cur = CATS[opts.index(sel) - 1] if sel != opts[0] else {
            "id": "", "kind": "main", "title": "", "icon": "⭐", "mission": "", "photo_url": "",
            "words": [], "sort": len(CATS) + 1, "active": True}
        with st.form("cat_" + (cur["id"] or "new")):
            ctitle = st.text_input("Title", cur["title"])
            cicon = st.text_input("Icon (emoji, used when there is no photo)", cur["icon"])
            ckind = st.selectbox("Type", ["main", "bonus"], index=["main", "bonus"].index(cur["kind"]), disabled=bool(cur["id"]))
            cmission = st.text_area("Mission", cur["mission"])
            csort = st.number_input("Order", value=int(cur["sort"]), step=1)
            cactive = st.checkbox("Active (visible to students)", cur["active"])
            cphoto = st.file_uploader("Photo of the place (jpg/png)", type=["jpg", "jpeg", "png"], key="ph_" + cur["id"])
            st.caption("Words: word, definition, example. Add rows at the bottom.")
            words = st.data_editor(pd.DataFrame(cur["words"] or [], columns=["word", "definition", "example"]),
                                   num_rows="dynamic", key="w_" + cur["id"], use_container_width=True)
            if st.form_submit_button("Save mission") and ctitle.strip():
                cid = cur["id"] or re.sub(r"[^a-z0-9]+", "-", ctitle.lower()).strip("-")
                wl = [[str(r.word), str(r.definition), str(r.example)] for r in words.fillna("").itertuples() if str(r.word).strip()]
                row = {"id": cid, "kind": ckind, "title": ctitle.strip(), "icon": cicon or "⭐", "mission": cmission,
                       "words": wl, "sort": int(csort), "active": cactive, "photo_url": cur["photo_url"]}
                if cphoto: row["photo_url"] = upload(resized(cphoto, 800), f"cat-{cid}.jpg", "image/jpeg")
                sb.table("categories").upsert(row).execute()
                st.success("Saved. Students see it the next time they open the app."); st.rerun()
        st.caption("Categories are never deleted: untick Active to hide one. Ids stay fixed so stamps are not lost.")

        st.subheader("Look, banners and dashboards")
        with st.form("look"):
            title = st.text_input("Camp title", cfg["camp_title"])
            banner = st.text_area("Home banner text", cfg["banner_text"])
            accent = st.color_picker("Accent color (buttons, progress bar)", cfg["accent"])
            a2 = st.color_picker("Soft color (mission boxes, secondary buttons)", cfg["accent2"] or "#e8f5ec")
            sc = st.color_picker("Stamp color", cfg["stamp_color"] or "#c0392b")
            rad = st.slider("Roundness of cards and buttons (28 = pill shape)", 0, 28, int(cfg["radius"]))
            img = st.file_uploader("Banner image (optional)", type=["jpg", "jpeg", "png"])
            rm = st.checkbox("Remove current banner image")
            at = st.text_input("Album title", cfg["album_title"])
            ao = st.text_input("Album final slide text", cfg["album_outro"])
            stt = st.text_input("Stamp text (two words work best)", cfg["stamp_text"])
            stimg = st.file_uploader("Custom stamp image (PNG, transparent)", type=["png"], key="stimg")
            strm = st.checkbox("Remove custom stamp image")
            req = st.slider("Stamps needed for the certificate", 1, len(MAIN), min(int(cfg["required_stamps"]), len(MAIN)))
            lb = st.checkbox("Show team leaderboard to students", cfg["show_leaderboard"])
            st.markdown("**Teacher dashboard widgets**")
            m = st.checkbox("Summary numbers", cfg["dash_metrics"])
            ch = st.checkbox("Team chart", cfg["dash_chart"])
            tb = st.checkbox("Student table", cfg["dash_table"])
            if st.form_submit_button("Save"):
                new = {"camp_title": title, "banner_text": banner, "accent": accent, "album_title": at,
                       "album_outro": ao, "required_stamps": req, "show_leaderboard": lb,
                       "dash_metrics": m, "dash_chart": ch, "dash_table": tb, "stamp_text": stt,
                       "accent2": "" if a2.lower() == "#e8f5ec" else a2,
                       "stamp_color": "" if sc.lower() == "#c0392b" else sc, "radius": rad}
                if strm: new["stamp_image"] = ""
                if stimg: new["stamp_image"] = upload(resized(stimg, 300, png=True), "stamp.png", "image/png")
                if rm: new["banner_image"] = ""
                if img:
                    new["banner_image"] = upload(resized(img, 900), "banner.jpg", "image/jpeg")
                sb.table("settings").upsert([{"key": k, "value": v} for k, v in new.items()]).execute()
                st.success("Saved. Students see it the next time they open the app.")
        if cfg["banner_image"]:
            st.image(cfg["banner_image"], width=300)
