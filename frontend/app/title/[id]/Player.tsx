'use client';
import {useEffect,useRef,useState} from 'react';
import s from './detail.module.css';
export default function Player({id,season,episode}:{id:string;season?:number;episode?:number}){
const [url,setUrl]=useState(''),[status,setStatus]=useState('idle');const controller=useRef<AbortController|null>(null);
useEffect(()=>()=>controller.current?.abort(),[]);
async function play(){controller.current?.abort();const c=new AbortController();controller.current=c;setStatus('loading');setUrl('');try{const r=await fetch('/api/playback/'+id+'?season='+(season??1)+'&episode='+(episode??1),{signal:c.signal});if(!r.ok)throw Error();const d=await r.json();if(!c.signal.aborted){setUrl(d.url);setStatus('ready')}}catch{if(!c.signal.aborted)setStatus('error')}}
return <div className={s.playback}>{url?<><video src={url} controls autoPlay playsInline preload="metadata" onError={()=>{setUrl('');setStatus('error')}}/><button onClick={()=>{setUrl('');setStatus('idle')}}>Close player</button></>:<button className={s.action} disabled={status==='loading'} onClick={play}>{status==='loading'?'Loading…':status==='error'?'Retry playback':'Watch now'}</button>}{status==='error'&&<p role="status">No playable source is currently available for this title.</p>}</div>}
