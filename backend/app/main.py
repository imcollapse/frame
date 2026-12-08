import asyncio
import os
from typing import Literal
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .metadata import TMDB, MetadataUnavailable, MetadataNotFound
from .resolver import Resolver, Media

app = FastAPI(title="Frame API", version="0.2.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "").split(",") if x.strip()]
if origins:
    app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET"], allow_headers=["Authorization"])
tmdb = TMDB()
resolver = Resolver([])

@app.exception_handler(MetadataUnavailable)
async def unavailable(request: Request, exc: MetadataUnavailable):
    return JSONResponse(status_code=503, content={"error":{"code":"metadata_unavailable","message":"Catalog temporarily unavailable"}}, headers={"Retry-After":"30"})

@app.exception_handler(MetadataNotFound)
async def missing(request: Request, exc: MetadataNotFound):
    return JSONResponse(status_code=404, content={"error":{"code":"not_found","message":"Title not found"}})

def image(path, size):
    return f"https://image.tmdb.org/t/p/{size}{path}" if path else None

def item(data, kind=None):
    return {"id":data["id"],"media_type":kind or data.get("media_type"),"title":data.get("title") or data.get("name"),"overview":data.get("overview"),"poster_url":image(data.get("poster_path"),"w500"),"backdrop_url":image(data.get("backdrop_path"),"w1280"),"release_date":data.get("release_date") or data.get("first_air_date"),"rating":data.get("vote_average")}

def listing(data, kind=None):
    return {"items":[item(x,kind) for x in data.get("results",[]) if (kind or x.get("media_type")) in ("movie","tv") and not x.get("adult")],"page":data.get("page",1),"total_pages":data.get("total_pages",1)}

@app.get("/api/v1/health")
async def health():
    return {"status":"ok","version":"0.2.0","metadata_configured":bool(tmdb.token),"playback_configured":bool(resolver.providers)}

@app.get("/api/v1/trending")
async def trending(page: int = Query(1,ge=1,le=500)):
    return listing(await tmdb.trending(page))

@app.get("/api/v1/search")
async def search(q: str = Query(min_length=1,max_length=200), page: int = Query(1,ge=1,le=500)):
    return listing(await tmdb.search(q,page))

@app.get("/api/v1/discover")
async def discover(media_type: Literal["movie","tv"]="movie", page: int=Query(1,ge=1,le=500), genre: int | None=Query(None,gt=0)):
    params={"page":page,"include_adult":"false"}
    if genre: params["with_genres"]=genre
    return listing(await tmdb.request("discover/"+media_type,**params),media_type)

@app.get("/api/v1/home")
async def home():
    feeds=[("trending","Trending","trending/all/week",None),("movies","Popular movies","movie/popular","movie"),("tv","Popular series","tv/popular","tv")]
    results=await asyncio.gather(*(tmdb.request(f[2]) for f in feeds),return_exceptions=True)
    shelves=[{"id":f[0],"title":f[1],"items":listing(r,f[3])["items"]} for f,r in zip(feeds,results) if isinstance(r,dict)]
    if not shelves: raise MetadataUnavailable()
    return {"featured":next((s["items"][0] for s in shelves if s["items"]),None),"shelves":shelves,"partial":len(shelves)!=len(feeds)}

async def detail(kind,id):
    if id<=0: raise HTTPException(422,"Invalid ID")
    data=await tmdb.detail(kind,id)
    return {**item(data,kind),"genres":data.get("genres",[]),"runtime":data.get("runtime"),"seasons":data.get("seasons",[])}

@app.get("/api/v1/movies/{id}")
async def movie(id:int):
    return await detail("movie",id)

@app.get("/api/v1/tv/{id}")
async def series(id:int):
    return await detail("tv",id)

@app.get("/api/v1/tv/{id}/seasons/{season}")
async def season(id:int,season:int):
    if id<=0 or season<0: raise HTTPException(422,"Invalid season")
    return await tmdb.request(f"tv/{id}/season/{season}")

@app.get("/api/v1/sources/{media_type}/{id}")
async def sources(media_type:Literal["movie","tv"],id:int,season:int|None=Query(None,ge=0),episode:int|None=Query(None,ge=1)):
    if id<=0 or (media_type=="tv" and (season is None or episode is None)) or (media_type=="movie" and (season is not None or episode is not None)):
        raise HTTPException(422,"Invalid media selection")
    result=await resolver.resolve(Media(str(id),media_type,season,episode))
    return {"status":result.status,"sources":result.sources,"provider":result.provider}
