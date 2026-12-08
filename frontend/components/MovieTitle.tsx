'use client';
import {useEffect,useState} from 'react';
import styles from './Home.module.css';
export default function MovieTitle({id,title}:{id:string;title:string}){const [logo,setLogo]=useState<string|null>(null);useEffect(()=>{const controller=new AbortController();fetch('/api/title-logo/'+encodeURIComponent(id),{signal:controller.signal}).then(r=>r.json()).then(d=>setLogo(typeof d.logo==='string'?d.logo:null)).catch(()=>{});return()=>controller.abort()},[id]);return <h1 className={styles.movieTitle}>{logo?<img src={logo} alt={title} onError={()=>setLogo(null)}/>:title}</h1>}