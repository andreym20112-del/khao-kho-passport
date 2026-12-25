# Khao Kho Passport – setup (≈20 min)

1. **Supabase**: New project → SQL Editor → paste `schema.sql` → Run.
2. Settings > API: copy **Project URL**, **anon key** (public) and **service_role key** (SECRET).
3. Open `index.html`, replace `PASTE_SUPABASE_URL` and `PASTE_SUPABASE_ANON_KEY`.
4. **GitHub**: new repo, upload `index.html`, Settings > Pages > deploy from main. That URL is your QR.
5. **Streamlit Cloud**: new app from a repo containing `teacher_panel.py` + `requirements.txt`
   (use a PRIVATE repo or keep keys only in Secrets). App Settings > Secrets:
   SUPABASE_URL = "https://xxxx.supabase.co"
   SUPABASE_SERVICE_KEY = "service_role key"
   TEACHER_PASSWORD = "choose one"
6. Test: join as a student on your phone, stamp with the code from the panel, post and approve a photo.
Never put the service_role key in index.html.

## Admin layer (v2)
- Run `schema_v2.sql` in Supabase after `schema.sql` (creates teams, settings and the leaderboard function).
- Add `ADMIN_PASSWORD = "..."` to the Streamlit secrets. Teachers use only TEACHER_PASSWORD;
  the admin types the admin password in the sidebar to unlock the "Admin" tab.

## v3: editable missions, photos, stamp, PDF
- Run `schema_v3.sql` in Supabase (after schema.sql and schema_v2.sql).
- Admin tab > "Missions, photos and vocabulary": edit titles, missions, words and upload one photo per category.
  The photo shows in black and white until the teacher stamps it, then turns to color with the stamp on top.
- Students can export their album as PDF from "My Album" (the 📄 button). Use Latin letters for names: Thai characters
  are not supported in the PDF.
- Upload photos from the other teacher through the Admin tab (they are shrunk automatically).
