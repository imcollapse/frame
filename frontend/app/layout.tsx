import type { Metadata } from 'next';
import { Geist } from 'next/font/google';
import './globals.css';
const geist=Geist({subsets:['latin'],variable:'--font-geist'});
export const metadata:Metadata={title:'Frame — Discover your next story',description:'Discover movies and series.'};
export default function Layout({children}:{children:React.ReactNode}){return <html lang="en" className={geist.variable}><body>{children}</body></html>}