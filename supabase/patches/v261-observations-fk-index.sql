-- Authorized 2026-10-28: additive follow-up index after production advisor readback.
create index if not exists observations_pet_owner_idx on public.health_observations(pet_id,owner_id);
