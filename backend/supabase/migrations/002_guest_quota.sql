begin;
create function public.reserve_guest_title(p_user uuid, p_media_key text)
returns boolean language plpgsql security invoker set search_path = '' as $$
declare allowed boolean;
begin
 if p_user is null or p_media_key is null or length(p_media_key) not between 1 and 120 then
   return false;
 end if;
 insert into public.guest_daily_playback(user_id, day, media_key)
 values (p_user, (now() at time zone 'UTC')::date, p_media_key)
 on conflict (user_id, day) do update set media_key = excluded.media_key
 where public.guest_daily_playback.media_key = excluded.media_key
 returning true into allowed;
 return coalesce(allowed,false);
end;
$$;
revoke all on function public.reserve_guest_title(uuid,text) from public, anon, authenticated;
grant execute on function public.reserve_guest_title(uuid,text) to service_role;
commit;
