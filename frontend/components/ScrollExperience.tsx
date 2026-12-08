'use client';
import {useEffect} from 'react';
import Lenis from 'lenis';
import gsap from 'gsap';
import {ScrollTrigger} from 'gsap/ScrollTrigger';
export default function ScrollExperience(){useEffect(()=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;gsap.registerPlugin(ScrollTrigger);const desktop=matchMedia('(pointer:fine)').matches;const lenis=desktop?new Lenis({duration:1.05,smoothWheel:true}):null;const tick=(t:number)=>lenis?.raf(t*1000);if(lenis){lenis.on('scroll',ScrollTrigger.update);gsap.ticker.add(tick);}const ctx=gsap.context(()=>{gsap.utils.toArray<HTMLElement>('[data-reveal]').forEach(el=>gsap.from(el,{y:22,opacity:0,duration:.65,ease:'power3.out',scrollTrigger:{trigger:el,start:'top 94%',once:true}}));});return()=>{ctx.revert();gsap.ticker.remove(tick);lenis?.destroy();};},[]);return null;}