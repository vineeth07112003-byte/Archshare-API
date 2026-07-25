-- ============================================================
-- ArchiShare — Supabase Storage setup
-- Run this in: Supabase Dashboard → SQL Editor (after schema.sql)
-- ============================================================

insert into storage.buckets (id, name, public)
values ('archshare-images', 'archshare-images', true)
on conflict (id) do nothing;

-- Public read so cover/post images work via the public URL returned
-- by storage_public_url(). Writes are not opened up here — uploads go
-- through the backend, which uses the service_role key and bypasses
-- storage RLS entirely.
create policy "Public read archshare-images"
on storage.objects for select
to public
using (bucket_id = 'archshare-images');
