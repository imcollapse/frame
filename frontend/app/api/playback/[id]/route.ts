import {NextResponse} from 'next/server';
const reply=(data:unknown,status=200)=>NextResponse.json(data,{status,headers:{'Cache-Control':'private, no-store'}});
function safeUrl(v:unknown){try{if(typeof v!=='string')return '';const u=new URL(v);return u.protocol==='https:'&&!u.username&&!u.password?u.href:''}catch{return ''}}
export async function GET(request:Request,{params}:{params:Promise<{id:string}>}){
const {id}=await params;if(!/^(movie|tv)-\d+$/.test(id))return reply({error:'Invalid title'},400);
const q=new URL(request.url).searchParams,season=q.get('season')||'1',episode=q.get('episode')||'1';
if(!/^\d{1,4}$/.test(season)||!/^\d{1,4}$/.test(episode))return reply({error:'Invalid episode'},400);
const key=id.startsWith('tv-')?id+':'+season+':'+episode:id;
try{
let item=JSON.parse(process.env.FRAME_AUTHORIZED_MEDIA||'{}')[key];
if(!item&&process.env.FRAME_MEDIA_PROVIDER_URL){const u=new URL(process.env.FRAME_MEDIA_PROVIDER_URL);if(u.protocol!=='https:')throw Error();u.searchParams.set('id',id);u.searchParams.set('season',season);u.searchParams.set('episode',episode);const res=await fetch(u,{cache:'no-store',redirect:'error',signal:AbortSignal.timeout(8000),headers:process.env.FRAME_MEDIA_PROVIDER_TOKEN?{Authorization:'Bearer '+process.env.FRAME_MEDIA_PROVIDER_TOKEN}:{}});if(res.status===404)return reply({error:'Playback unavailable'},404);if(!res.ok)throw Error();item=await res.json()}
const sources=(Array.isArray(item?.sources)?item.sources:item?.url?[item]:[]).slice(0,20).flatMap((x:{url?:unknown;label?:unknown})=>{const url=safeUrl(x?.url);return url?[{url,label:String(x.label||'Default').slice(0,60)}]:[]});
const subtitles=(Array.isArray(item?.subtitles)?item.subtitles:[]).slice(0,30).flatMap((x:{url?:unknown;language?:unknown;label?:unknown})=>{const url=safeUrl(x?.url);return url?[{url,language:String(x.language||'en').slice(0,20),label:String(x.label||'Subtitle').slice(0,60)}]:[]});
return sources.length?reply({sources,subtitles,url:sources[0].url}):reply({error:'Playback unavailable'},404)
}catch{return reply({error:'Provider temporarily unavailable'},503)}
}
