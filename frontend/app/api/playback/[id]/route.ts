import {NextResponse} from 'next/server';
export async function GET(request:Request,{params}:{params:Promise<{id:string}>}){
 const {id}=await params;
 if(!/^(movie|tv)-\d+$/.test(id))return NextResponse.json({error:'Invalid title'},{status:400});
 const q=new URL(request.url).searchParams;
 const season=q.get('season')||'1',episode=q.get('episode')||'1';
 if(!/^\d{1,4}$/.test(season)||!/^\d{1,4}$/.test(episode))return NextResponse.json({error:'Invalid episode'},{status:400});
 const key=id.startsWith('tv-')?id+':'+season+':'+episode:id;
 try{const entries=JSON.parse(process.env.FRAME_AUTHORIZED_MEDIA||'{}');const item=entries[key];if(!item||typeof item.url!=='string')return NextResponse.json({error:'Playback unavailable'},{status:404});const url=new URL(item.url);if(url.protocol!=='https:')throw Error();return NextResponse.json({url:url.href,type:'video/mp4'},{headers:{'Cache-Control':'private, no-store'}})}catch{return NextResponse.json({error:'Playback unavailable'},{status:503})}
}
