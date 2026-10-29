-- APPROVAL REQUIRED. Do not apply this file to production from CI or the app.
-- Owner authorized subsequent application on 2026-10-29. This commit only stores the draft.
-- Additive column for appetite dry/wet/snack/fresh. Brand stays in food_type.
-- Backfill copies a category only when food_type is exactly an old category label.
-- food_type itself is not rewritten, cleared, or merged into the new column.
begin;
set local lock_timeout='5s';
set local statement_timeout='60s';

alter table public.health_observations
  add column if not exists food_form text not null default '';

update public.health_observations
set food_form=case food_type
  when '乾糧' then 'dry'
  when '罐頭' then 'wet'
  when '罐頭／濕食' then 'wet'
  when '濕食' then 'wet'
  when '濕糧' then 'wet'
  when '零食' then 'snack'
  when '鮮食' then 'fresh'
  else food_form
end
where kind='appetite' and food_form='' and food_type in ('乾糧','罐頭','罐頭／濕食','濕食','濕糧','零食','鮮食');

do $$ begin
  if not exists(select 1 from pg_constraint where conrelid='public.health_observations'::regclass and conname='observations_food_form_check') then
    alter table public.health_observations
      add constraint observations_food_form_check
      check ((kind='appetite' and food_form in ('','dry','wet','snack','fresh')) or (kind<>'appetite' and food_form=''));
  end if;
end $$;

comment on column public.health_observations.food_form is
  'Appetite texture only: dry, wet, snack, fresh, or empty. Brand stays in food_type. Not applied to production by this draft.';
commit;
