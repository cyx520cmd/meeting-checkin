# Meeting Check-in on Netlify + Supabase

## 1) Supabase setup

1. Create a Supabase project.
2. Open SQL Editor and run: `supabase/schema.sql`.
3. Copy:
   - `Project URL` -> `SUPABASE_URL`
   - `service_role` key -> `SUPABASE_SERVICE_ROLE_KEY`

## 2) Deploy to Netlify

1. Push this folder to GitHub.
2. In Netlify, import the GitHub repository.
3. Build settings:
   - Build command: leave empty (or `npm run build`)
   - Publish directory: `public`
   - Functions directory: `netlify/functions` (already in `netlify.toml`)
4. Environment variables in Netlify:
   - `SUPABASE_URL`
   - `SUPABASE_SERVICE_ROLE_KEY`
5. Deploy site.

## 3) Use

- Open site homepage and create meeting.
- System shows:
  - Participant link (`/checkin.html?token=...`)
  - Admin link (`/admin.html?token=...`)
  - QR code for participant link
- Participants submit name in check-in page.
- Admin page shows list and can export CSV.

## 4) Security notes

- `SUPABASE_SERVICE_ROLE_KEY` must only be set in Netlify environment variables.
- Never expose service role key in frontend JS.
- Admin page currently uses token-based access. Keep admin link private.
