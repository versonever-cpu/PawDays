-- PawDays｜正式 Supabase 雙帳號 RLS 實測（PD-21-02）— 整段一定回滾，不留任何資料
-- 用法：持有人同意後，貼到 Supabase SQL Editor 執行（或由 Claude 經連接器執行，需在確認視窗按同意）。
-- 結果：一定會以錯誤結束，錯誤訊息開頭是 RLS_REPORT，後面是 JSON：
--   a_visible  A 帳號在每張表看得到的筆數（應該全部是 1）
--   failures   任何越權成功的項目（應該是空陣列 []）
-- 因為最後一定 RAISE，整個 DO 區塊（含暫時建立的兩個測試帳號與紀錄）都會被回滾。
-- 不讀寫任何既有使用者資料；測試帳號 email 用 example.invalid，不會寄信。
do $$
declare
  a uuid := gen_random_uuid(); b uuid := gen_random_uuid();
  pa uuid := gen_random_uuid(); pb uuid := gen_random_uuid();
  ma uuid := gen_random_uuid(); mb uuid := gen_random_uuid();
  da uuid := gen_random_uuid(); dbb uuid := gen_random_uuid();
  t text; n bigint; rep jsonb := '{}'::jsonb; fails text[] := '{}';
  tabs text[] := array['pets','diary_entries','health_records','medications','medication_logs','fund_transactions',
                       'walk_sessions','media_assets','health_observations','care_routines'];
begin
  -- 有安裝才測的表（v29 之後）。
  if to_regclass('public.record_archive') is not null then tabs := tabs || array['record_archive','completed_record_retention']; end if;

  insert into auth.users(id, aud, role, email) values
    (a,'authenticated','authenticated','rls-a-'||a||'@example.invalid'),
    (b,'authenticated','authenticated','rls-b-'||b||'@example.invalid');
  insert into public.pets(id,owner_id,name,species,joined_on) values (pa,a,'RLS-A','cat','2025-01-01'),(pb,b,'RLS-B','dog','2025-01-01');
  insert into public.diary_entries(id,pet_id,owner_id,occurred_on,note) values (da,pa,a,'2026-10-01','a'),(dbb,pb,b,'2026-10-01','b');
  insert into public.health_records(pet_id,owner_id,kind,occurred_on,note) values (pa,a,'other','2026-10-01','a'),(pb,b,'other','2026-10-01','b');
  insert into public.medications(id,pet_id,owner_id,name) values (ma,pa,a,'a'),(mb,pb,b,'b');
  insert into public.medication_logs(pet_id,owner_id,medication_id,dose_on,status) values (pa,a,ma,'2026-10-01','taken'),(pb,b,mb,'2026-10-01','taken');
  insert into public.fund_transactions(pet_id,owner_id,kind,amount_minor,note,occurred_on) values (pa,a,'expense',100,'a','2026-10-01'),(pb,b,'expense',100,'b','2026-10-01');
  insert into public.walk_sessions(pet_id,owner_id,started_at,ended_at,duration_seconds) values (pa,a,now()-interval '10 min',now(),600),(pb,b,now()-interval '10 min',now(),600);
  insert into public.media_assets(pet_id,owner_id,diary_id,object_path,mime_type,size_bytes) values
    (pa,a,da,a||'/'||pa||'/x.jpg','image/jpeg',10),(pb,b,dbb,b||'/'||pb||'/y.jpg','image/jpeg',10);
  insert into public.health_observations(pet_id,owner_id,recorded_by,kind,status,occurred_at,occurred_on,utc_offset_minutes) values
    (pa,a,a,'stool','formed','2026-10-01T04:00:00Z','2026-10-01',480),(pb,b,b,'stool','formed','2026-10-01T04:00:00Z','2026-10-01',480);
  insert into public.care_routines(pet_id,owner_id,kind,title,repeat_unit,repeat_every,next_due_on) values
    (pa,a,'bath','a','week',1,current_date),(pb,b,'bath','b','week',1,current_date);
  if 'record_archive' = any(tabs) then
    execute $q$insert into public.record_archive(source_table,id,pet_id,owner_id,record_on,row_data,run_id)
      select 'health_records', x, p, o, date '2025-01-01', jsonb_build_object('id',x,'owner_id',o,'pet_id',p), gen_random_uuid()
        from (values (gen_random_uuid(),$1,$2),(gen_random_uuid(),$3,$4)) v(x,p,o)$q$ using pa,a,pb,b;
    execute 'insert into public.completed_record_retention(pet_id,owner_id) values ($1,$2),($3,$4)' using pa,a,pb,b;
  end if;

  -- 以 A 的身分（authenticated）檢查。
  perform set_config('request.jwt.claim.sub', a::text, true);
  perform set_config('request.jwt.claims', json_build_object('sub',a,'role','authenticated')::text, true);
  perform set_config('role','authenticated', true);
  foreach t in array tabs loop
    execute format('select count(*) from public.%I', t) into n;
    rep := rep || jsonb_build_object(t, n);
    if n <> 1 then fails := fails || (t||': A 看得到 '||n||' 筆（應為 1）'); end if;
    begin
      execute format('update public.%I set owner_id = owner_id where owner_id = $1', t) using b;
      get diagnostics n = row_count; if n <> 0 then fails := fails || (t||': A 改到 B 的列'); end if;
    exception when others then null; end;
    begin
      execute format('delete from public.%I where owner_id = $1', t) using b;
      get diagnostics n = row_count; if n <> 0 then fails := fails || (t||': A 刪到 B 的列'); end if;
    exception when others then null; end;
  end loop;
  begin insert into public.diary_entries(pet_id,owner_id,occurred_on,note) values (pb,b,'2026-10-02','forged'); fails := fails || 'A 能以 B 的身分新增'; exception when others then null; end;
  begin insert into public.diary_entries(pet_id,owner_id,occurred_on,note) values (pb,a,'2026-10-02','into B pet'); fails := fails || 'A 能寫進 B 的毛孩'; exception when others then null; end;
  begin update public.pets set owner_id = b where id = pa; get diagnostics n = row_count; if n <> 0 then fails := fails || 'A 能把毛孩轉給 B'; end if; exception when others then null; end;
  begin insert into public.media_assets(pet_id,owner_id,object_path,mime_type,size_bytes) values (pa,a,b||'/'||pb||'/steal.jpg','image/jpeg',10); fails := fails || 'A 能登記 B 路徑的照片'; exception when others then null; end;
  begin
    select count(*) into n from storage.objects where name like b::text || '/%';
    if n <> 0 then fails := fails || 'A 看得到 B 的 Storage 檔案'; end if;
  exception when others then null; end;
  begin
    insert into storage.objects(bucket_id, name, owner) values ((select id from storage.buckets order by id limit 1), b||'/'||pb||'/guess.jpg', a);
    fails := fails || 'A 能上傳到 B 的 Storage 路徑';
  exception when others then null; end;

  -- 不帶條件的刪除（只需要 DELETE 政策、不經 SELECT 政策）：A 只能刪掉自己的列。
  foreach t in array (select array_agg(x order by i desc) from unnest(tabs) with ordinality u(x,i)) loop
    begin execute format('delete from public.%I', t); exception when others then null; end;
  end loop;
  perform set_config('role', session_user, true);
  foreach t in array tabs loop
    execute format('select count(*) from public.%I where owner_id = $1', t) into n using b;
    if n <> 1 then fails := fails || (t||': A 的無條件刪除動到 B 的資料（B 剩 '||n||' 筆）'); end if;
  end loop;

  -- 匿名：什麼都讀不到。
  perform set_config('role','anon', true);
  perform set_config('request.jwt.claim.sub', '', true);
  perform set_config('request.jwt.claims', '{"role":"anon"}', true);
  foreach t in array tabs loop
    begin
      execute format('select count(*) from public.%I', t) into n;
      if n <> 0 then fails := fails || ('匿名看得到 '||t); end if;
    exception when insufficient_privilege then null; end;
  end loop;

  raise exception 'RLS_REPORT %', jsonb_build_object('a_visible', rep, 'failures', to_jsonb(fails))::text;
end$$;
