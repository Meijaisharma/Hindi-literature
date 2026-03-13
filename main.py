import os, asyncio
from telethon import TelegramClient
from aiohttp import web
import aiohttp_cors

API_ID = 34092408
API_HASH = "13bdb62f6a9424169574109474cd6bde"
SESSION_NAME = "PathshalaSession"
CHANNEL_USERNAME = "pathshalax"

client = TelegramClient(SESSION_NAME, API_ID, API_HASH, connection_retries=None, auto_reconnect=True)
routes = web.RouteTableDef()
thumb_cache = {}

def get_real_id(class_id): return int(class_id) + 1 if 1 <= int(class_id) <= 115 else int(class_id) + 43 if int(class_id) >= 116 else int(class_id)

OFFLINE_GAME_HTML = """
<div id="offlineDino" style="display:none; position:fixed; inset:0; background:#f7f7f7; z-index:999999; flex-direction:column; align-items:center; padding-top:20vh; font-family:'Courier New', monospace; user-select:none; touch-action:none;">
    <h1 style="color:#535353; font-size:24px; font-weight:bold; margin-bottom:10px;">No internet connection</h1>
    <p id="startMsg" style="color:#777; font-size:14px; margin-bottom:30px; animation:blink 1s infinite;">Tap screen to start game 🦖</p>
    <canvas id="dinoCanvas" width="600" height="150" style="max-width:100%; border-bottom:1px solid #535353; cursor:pointer;"></canvas>
    <p id="dinoScore" style="color:#535353; font-size:18px; font-weight:bold; margin-top:20px;">Score: 0</p>
</div>
<style>@keyframes blink { 50% { opacity:0; } }</style>
<script>
    const cvs = document.getElementById('dinoCanvas'); const ctx = cvs.getContext('2d');
    let dino={x:50, y:100, w:22, h:24, dy:0, jump:-10}, gravity=0.6, isJumping=false, cacti=[], gameSpeed=4.5, score=0, animId, gameStarted=false, isOffline=!navigator.onLine;
    let cactusTypes =[{w:15, h:30}, {w:25, h:35}, {w:40, h:30}];
    function drawDino() { ctx.fillStyle='#535353'; ctx.fillRect(dino.x, dino.y, dino.w, dino.h); ctx.fillRect(dino.x+12, dino.y-10, 14, 12); ctx.fillRect(dino.x+26, dino.y-8, 4, 4); }
    function loopDino() {
        if(!isOffline || !gameStarted) return; ctx.clearRect(0,0,600,150);
        dino.dy += gravity; dino.y += dino.dy; if(dino.y >= 100) { dino.y=100; isJumping=false; dino.dy=0; }
        drawDino();
        if(Math.random() < 0.015 && (!cacti.length || 600 - cacti[cacti.length-1].x > 250)) { let t = cactusTypes[Math.floor(Math.random()*cactusTypes.length)]; cacti.push({x:600, w:t.w, h:t.h}); }
        for(let i=0; i<cacti.length; i++) {
            cacti[i].x -= gameSpeed; ctx.fillStyle='#535353'; ctx.fillRect(cacti[i].x, 130-cacti[i].h, cacti[i].w, cacti[i].h);
            if(dino.x < cacti[i].x+cacti[i].w && dino.x+dino.w > cacti[i].x && dino.y < 130 && dino.y+dino.h > 130-cacti[i].h) { gameStarted=false; document.getElementById('startMsg').innerText="Game Over! Tap to restart"; document.getElementById('startMsg').style.display='block'; }
        }
        if(cacti.length && cacti[0].x < -50) cacti.shift(); score += 0.05; gameSpeed += 0.001; document.getElementById('dinoScore').innerText = 'Score: ' + Math.floor(score); animId = requestAnimationFrame(loopDino);
    }
    document.getElementById('offlineDino').addEventListener('pointerdown', () => { if(!gameStarted) { gameStarted=true; score=0; cacti=[]; gameSpeed=4.5; document.getElementById('startMsg').style.display='none'; loopDino(); } else if(!isJumping) { isJumping=true; dino.dy=dino.jump; } });
    window.addEventListener('offline', () => { isOffline=true; document.getElementById('offlineDino').style.display='flex'; }); window.addEventListener('online', () => { isOffline=false; document.getElementById('offlineDino').style.display='none'; cancelAnimationFrame(animId); });
    if(isOffline) document.getElementById('offlineDino').style.display='flex';
</script>
"""
HOME_HTML_A = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"><title>हिंदी साहित्य - PathshalaX</title><script src="https://cdn.tailwindcss.com"></script><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Outfit:wght@300;400;600;800&family=Rozha+One&display=swap" rel="stylesheet"><style>body { font-family: 'Outfit', sans-serif; background-color: #f2f2f7; color: #000; } .rozha { font-family: 'Rozha One', serif; } .cinzel { font-family: 'Cinzel', serif; } .glass-nav { background: rgba(255, 255, 255, 0.85); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(0,0,0,0.05); } .card { background: #fff; border-radius: 24px; box-shadow: 0 10px 30px rgba(0,0,0,0.03); transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1); padding: 12px; display: block; text-decoration: none; color: inherit; } .card:active { transform: scale(0.95); } .bottom-bar { background: rgba(0,0,0,0.85); backdrop-filter: blur(15px); border-radius: 40px; padding: 12px 24px; display: flex; gap: 30px; align-items: center; justify-content: center; box-shadow: 0 15px 40px rgba(0,0,0,0.3); max-width: 400px; margin: 0 auto; } .view-section { display: none; padding-top: 100px; } .view-section.active { display: block; }</style></head><body class="pb-32">""" + OFFLINE_GAME_HTML + """
<nav class="glass-nav fixed top-0 w-full z-40 px-6 lg:px-12 pt-10 pb-4 flex justify-between items-center shadow-sm transition-all"><h1 class="text-3xl font-black tracking-tight text-gray-900 rozha transition-all" id="headerTitle">हिंदी साहित्य</h1><div class="w-10 h-10 rounded-full bg-white shadow border border-gray-100 flex items-center justify-center cursor-pointer active:scale-90" onclick="setView('search')"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg></div></nav>
<div id="viewHome" class="view-section active max-w-7xl mx-auto"><div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 md:gap-6 px-6 lg:px-12" id="cardContainerHome"></div></div>
<div id="viewSearch" class="view-section max-w-7xl mx-auto px-6 lg:px-12">
    <div class="w-full bg-white rounded-full flex items-center px-5 py-3.5 shadow-lg mb-8 border border-gray-100"><svg viewBox="0 0 24 24" width="22" height="22" fill="#666"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>
    <input type="number" id="searchInput" placeholder="Enter Lecture No..." class="flex-1 outline-none border-none bg-transparent px-3 text-gray-900 font-bold text-lg" oninput="renderCards()" onkeydown="if(event.key==='Enter') this.blur();">
    <svg onclick="clearSearch()" viewBox="0 0 24 24" width="24" height="24" fill="#ef4444" class="cursor-pointer active:scale-75"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div>
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 md:gap-6" id="cardContainerSearch"></div>
</div>
<div id="viewLike" class="view-section max-w-7xl mx-auto"><div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 md:gap-6 px-6 lg:px-12" id="cardContainerLike"></div></div>
<div class="text-center mt-12 mb-8 text-gray-400 text-xs font-black tracking-widest uppercase cinzel">Crafted with ♥️ By Jai Sharma</div>
<div class="fixed bottom-6 left-0 right-0 z-50 flex justify-center pointer-events-none"><div class="bottom-bar pointer-events-auto"><svg id="navHome" onclick="setView('home')" viewBox="0 0 24 24" width="26" height="26" fill="white" class="cursor-pointer transition-all duration-200 active:scale-75"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg><svg id="navSearch" onclick="setView('search')" viewBox="0 0 24 24" width="24" height="24" fill="white" class="cursor-pointer opacity-50 hover:opacity-100 transition-all duration-200 active:scale-75"><path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg><svg id="navLike" onclick="setView('like')" viewBox="0 0 24 24" width="24" height="24" fill="white" class="cursor-pointer opacity-50 transition-all duration-200 active:scale-75"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg></div></div>
"""
HOME_HTML_B = """<script>
    let likedClasses = JSON.parse(localStorage.getItem('likedClasses') || '[]'); let totalClasses = 157; let currentView = 'home';
    function createCard(i) {
        let isLiked = likedClasses.includes(i); let heartFill = isLiked ? '#ef4444' : 'none'; let heartStroke = isLiked ? '#ef4444' : '#fff'; let heartClass = isLiked ? 'text-red-500 scale-110' : 'text-gray-100 hover:scale-110';
        return `<a href="/player?id=${i}" class="card hover:shadow-xl relative"><div class="w-full aspect-video md:aspect-[4/3] rounded-xl bg-gray-200 relative overflow-hidden"><img src="/thumb/${i}" loading="lazy" class="w-full h-full object-cover transition-opacity duration-500" onload="this.style.opacity=1" style="opacity:0" onerror="this.src='https://via.placeholder.com/300x200.png?text=Class+${i}';this.style.opacity=1;" /><div class="absolute top-2 right-2 bg-black/30 backdrop-blur-md rounded-full p-2 shadow-sm transition-all duration-300 active:scale-75 ${heartClass}" onclick="toggleLike(event, ${i}); return false;"><svg viewBox="0 0 24 24" width="16" height="16" fill="${heartFill}" stroke="${heartStroke}" stroke-width="2"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg></div><div class="absolute bottom-2 left-2 bg-black/60 backdrop-blur text-white p-1 rounded-full"><svg viewBox="0 0 24 24" width="14" height="14" fill="white"><path d="M8 5v14l11-7z"/></svg></div></div><div class="px-1 mt-2"><p class="text-[11px] text-gray-500 font-extrabold mb-0.5 tracking-wider">LECTURE #${i}</p><h3 class="text-[16px] font-bold text-gray-900 leading-tight rozha">हिंदी साहित्य (कक्षा ${i})</h3></div></a>`;
    }
    function renderHome() { let html=''; for(let i=1; i<=totalClasses; i++) html += createCard(i); document.getElementById('cardContainerHome').innerHTML = html; }
    function renderLike() { let html=''; likedClasses.forEach(i => html += createCard(i)); document.getElementById('cardContainerLike').innerHTML = html || `<div class="col-span-full text-center text-gray-500 py-10 font-bold text-xl">No liked classes yet.</div>`; }
    function renderCards() { let q = document.getElementById('searchInput').value.trim(); let html=''; let found=false; for(let i=1; i<=totalClasses; i++) { if(q && i.toString() === q) { html += createCard(i); found=true; } } document.getElementById('cardContainerSearch').innerHTML = found ? html : `<div class="col-span-full text-center text-gray-500 py-10 font-bold text-xl">Class not found.</div>`; }
    function toggleLike(e, id) { e.preventDefault(); e.stopPropagation(); if (likedClasses.includes(id)) likedClasses = likedClasses.filter(v => v !== id); else likedClasses.push(id); localStorage.setItem('likedClasses', JSON.stringify(likedClasses)); renderHome(); renderLike(); if(currentView==='search') renderCards(); }
    function setView(view) { currentView = view; document.getElementById('navHome').classList.toggle('opacity-50', view !== 'home'); document.getElementById('navHome').classList.toggle('scale-110', view === 'home'); document.getElementById('navSearch').classList.toggle('opacity-50', view !== 'search'); document.getElementById('navSearch').classList.toggle('scale-110', view === 'search'); document.getElementById('navLike').classList.toggle('opacity-50', view !== 'like'); document.getElementById('navLike').classList.toggle('scale-110', view === 'like'); document.querySelectorAll('.view-section').forEach(v => v.classList.remove('active')); document.getElementById('view'+view.charAt(0).toUpperCase()+view.slice(1)).classList.add('active'); let title = document.getElementById('headerTitle'); if(view==='home') { title.innerText='हिंदी साहित्य'; title.className='text-3xl font-black tracking-tight text-gray-900 rozha transition-all'; } else if(view==='search') { title.innerText='SEARCH LECTURE'; title.className='text-[15px] font-bold tracking-widest text-gray-600 cinzel transition-all mt-1'; document.getElementById('searchInput').focus(); } else { title.innerText='FAVORITES'; title.className='text-[15px] font-bold tracking-widest text-gray-600 cinzel transition-all mt-1'; renderLike(); } }
    function clearSearch() { document.getElementById('searchInput').value = ''; renderCards(); document.getElementById('searchInput').focus(); }
    window.onload = () => { renderHome(); renderLike(); };
</script></body></html>"""
HOME_HTML = HOME_HTML_A + HOME_HTML_B
STANDARD_PLAYER_HTML_A = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"><title>Class __ID__</title><script src="https://cdn.tailwindcss.com"></script><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Outfit:wght@300;400;600;800&family=Rozha+One&display=swap" rel="stylesheet"><style>* { -webkit-tap-highlight-color: transparent !important; outline:none; } body { background-color: #f8f9fa; font-family: 'Outfit', sans-serif; margin:0; padding-bottom:50px;} .rozha { font-family: 'Rozha One', serif; } .cinzel { font-family: 'Cinzel', serif; } .glass-card { background: white; border-radius: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.05); border: 1px solid rgba(0,0,0,0.02); } .video-wrapper { width: 100%; aspect-ratio: 16/9; max-height: 80vh; background: #000; position: relative; margin: 0 auto; display: flex; align-items: center; overflow:hidden; } video { width: 100%; height: 100%; object-fit: contain; }
.std-controls { position:absolute; bottom:0; left:0; right:0; display:flex; align-items:center; justify-content:space-between; padding:10px 15px; background:linear-gradient(to top, rgba(0,0,0,0.9), transparent); transition:opacity 0.2s ease-in-out; opacity:0; pointer-events:none; z-index:20; gap:12px; } .std-controls.active { opacity:1; pointer-events:auto; }
.btn-cinema { background: #eab308; color: black; padding: 4px 10px; border-radius: 6px; font-weight: 800; font-size: 11px; cursor: pointer; white-space: nowrap; box-shadow: 0 0 10px rgba(234,179,8,0.4); } .btn-cinema:active{ transform:scale(0.9); }
input[type=range] { -webkit-appearance:none; background:rgba(255,255,255,0.3); height:4px; border-radius:2px; cursor:pointer; flex:1; } input[type=range]::-webkit-slider-thumb { -webkit-appearance:none; height:14px; width:14px; border-radius:50%; background:#38bdf8; box-shadow:0 0 10px #38bdf8; }
.tap-zone { position:absolute; top:0; bottom:40px; width:40%; z-index:10; cursor:pointer; } .tap-left { left:0; } .tap-right { right:0; }
.ripple-fx { position:absolute; width:100px; height:100px; background:rgba(255,255,255,0.3); border-radius:50%; transform:translate(-50%, -50%) scale(0); animation:rippleAnim 0.5s cubic-bezier(0.4, 0, 0.2, 1) forwards; pointer-events:none; z-index:15; } @keyframes rippleAnim { to { transform:translate(-50%, -50%) scale(3); opacity:0; } }
.skip-indicator { position:absolute; top:40%; background:rgba(0,0,0,0.7); backdrop-filter:blur(5px); color:white; padding:8px 16px; border-radius:20px; font-weight:bold; font-size:14px; opacity:0; transition:opacity 0.2s; display:flex; align-items:center; gap:5px; z-index:25; pointer-events:none; transform:translateY(-50%); } .skip-left { left:15%; } .skip-right { right:15%; }
</style></head><body class="pb-10">"""
STANDARD_PLAYER_HTML_B = OFFLINE_GAME_HTML + """<div class="w-full bg-black shadow-xl sticky top-0 z-50"><div class="max-w-6xl mx-auto video-wrapper" id="videoContainer">
    <video id="videoPlayer" playsinline><source src="/stream/__ID__" type="video/mp4" /></video>
    <div class="tap-zone tap-left" id="zoneLeft"></div><div class="tap-zone tap-right" id="zoneRight"></div>
    <div id="skipLeft" class="skip-indicator skip-left"><svg viewBox="0 0 24 24" width="18" height="18" fill="white"><path d="M11 18V6l-8.5 6 8.5 6zm.5-6l8.5 6V6l-8.5 6z"/></svg> 15s</div>
    <div id="skipRight" class="skip-indicator skip-right">15s <svg viewBox="0 0 24 24" width="18" height="18" fill="white"><path d="M4 18l8.5-6L4 6v12zm9-12v12l8.5-6L13 6z"/></svg></div>
    <div class="std-controls active" id="controls">
        <svg id="playBtn" viewBox="0 0 24 24" width="28" height="28" fill="white" onclick="togglePlay(event)" style="cursor:pointer;"><path d="M8 5v14l11-7z"/></svg>
        <svg id="pauseBtn" viewBox="0 0 24 24" width="28" height="28" fill="white" style="display:none;cursor:pointer;" onclick="togglePlay(event)"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>
        <span id="currentTime" style="color:white; font-size:12px; font-weight:bold;">0:00</span>
        <input type="range" id="progressBar" value="0" min="0" max="100" step="0.1">
        <div class="btn-cinema" onclick="goToCinema()">[ ] CINEMA</div>
    </div>
</div></div>
<div class="max-w-4xl mx-auto px-4 lg:px-8 py-6 md:py-10"><div class="flex items-center gap-4 mb-6"><div class="w-10 h-10 bg-white shadow border border-gray-100 rounded-full flex items-center justify-center cursor-pointer active:scale-90 transition flex-shrink-0" onclick="window.location.href='/'"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg></div><h1 class="text-2xl md:text-3xl font-black text-gray-900 rozha">Lecture __ID__</h1></div><div class="glass-card p-6 md:p-8 text-[16px] md:text-lg text-gray-800 whitespace-pre-wrap leading-relaxed rozha shadow-lg">__CAPTION__</div></div><div class="text-center py-6 text-gray-400 text-[10px] md:text-xs font-black tracking-widest uppercase cinzel">Crafted with ♥️ By Jai Sharma</div>
<script>
const vidId = "__ID__"; const video = document.getElementById('videoPlayer'), controls = document.getElementById('controls'), playBtn = document.getElementById('playBtn'), pauseBtn = document.getElementById('pauseBtn'), progressBar = document.getElementById('progressBar'), currentTimeEl = document.getElementById('currentTime');
function formatTime(s) { let h=Math.floor(s/3600), m=Math.floor((s%3600)/60), sc=Math.floor(s%60); return (h>0?h+":":"")+(m<10?"0":"")+m+":"+(sc<10?"0":"")+sc; }
video.addEventListener('loadedmetadata', () => { let saved = localStorage.getItem('vid_'+vidId); if(saved) video.currentTime = parseFloat(saved); });
let hideTimer; function resetHideTimer() { clearTimeout(hideTimer); if(!video.paused) hideTimer = setTimeout(()=>controls.classList.remove('active'), 2500); }
function toggleControls(e) { if(e && e.target.tagName==='INPUT') return; if(controls.classList.contains('active')) { controls.classList.remove('active'); clearTimeout(hideTimer); } else { controls.classList.add('active'); resetHideTimer(); } }
function togglePlay(e) { if(e) e.stopPropagation(); video.paused ? video.play() : video.pause(); controls.classList.add('active'); resetHideTimer(); }
video.addEventListener('play', ()=>{ playBtn.style.display='none'; pauseBtn.style.display='block'; resetHideTimer(); });
video.addEventListener('pause', ()=>{ playBtn.style.display='block'; pauseBtn.style.display='none'; controls.classList.add('active'); clearTimeout(hideTimer); });
video.addEventListener('timeupdate', ()=>{ if(!video.duration)return; let v=(video.currentTime/video.duration)*100; progressBar.value=v; currentTimeEl.textContent=formatTime(video.currentTime); progressBar.style.background=`linear-gradient(to right, #38bdf8 ${v}%, rgba(255,255,255,0.3) ${v}%)`; localStorage.setItem('vid_'+vidId, video.currentTime); });
progressBar.addEventListener('input', (e)=> { video.currentTime=(e.target.value/100)*video.duration; resetHideTimer(); });
let lastTap = 0, tapTimer;
document.getElementById('videoContainer').addEventListener('pointerup', (e) => {
    if(e.target.tagName==='INPUT' || e.target.closest('.std-controls') || e.target.closest('.btn-cinema')) return;
    let now = Date.now(), x = e.clientX; let isEdge = x < window.innerWidth * 0.3 || x > window.innerWidth * 0.7;
    if(now - lastTap < 300 && isEdge) { clearTimeout(tapTimer); let isRight = x > window.innerWidth/2; skip(isRight ? 15 : -15, e); lastTap=0; }
    else { lastTap = now; tapTimer = setTimeout(() => toggleControls(e), 300); }
});
function skip(sec, e) { video.currentTime = Math.max(0, Math.min(video.duration, video.currentTime + sec)); controls.classList.add('active'); resetHideTimer(); if(e) { let circle = document.createElement('div'); circle.className='ripple-fx'; circle.style.left=e.clientX+'px'; circle.style.top=(e.clientY - document.getElementById('videoContainer').getBoundingClientRect().top)+'px'; document.getElementById('videoContainer').appendChild(circle); setTimeout(()=>circle.remove(), 500); let ind = sec>0 ? document.getElementById('skipRight') : document.getElementById('skipLeft'); ind.style.opacity=1; clearTimeout(ind.t); ind.t=setTimeout(()=>ind.style.opacity=0,500); } }
function goToCinema() { window.location.href = '/cinema?id=__ID__'; }

// AUTO-FULLSCREEN ON PHONE ROTATE
window.addEventListener("orientationchange", function() { if(window.orientation === 90 || window.orientation === -90) goToCinema(); });
</script></body></html>"""
CINEMA_HTML_PART1 = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"><title>__TITLE__</title><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Outfit:wght@300;400;600;800&family=Rozha+One&display=swap" rel="stylesheet"><style>
* { -webkit-tap-highlight-color: transparent !important; outline:none; } body,html{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;font-family:'Outfit',sans-serif;user-select:none;-webkit-user-select:none;}
.video-container{position:relative;width:100%;height:100dvh;display:flex;justify-content:center;align-items:center;background:#000; touch-action:none;} video{width:100%;height:100%;object-fit:contain;} .video-fill { object-fit: cover !important; }
#brightnessOverlay { position:absolute; inset:0; background:black; opacity:0; pointer-events:none; z-index:5; }
.loader-overlay{position:absolute;inset:0;display:flex;justify-content:center;align-items:center;background:rgba(0,0,0,0.85);z-index:50; transition:opacity 0.3s ease; pointer-events:none;}
.cyber-loader { position: relative; width: 60px; height: 60px; border-radius: 50%; background: conic-gradient(from 0deg, #4285F4, #DB4437, #F4B400, #0F9D58, #4285F4); animation: spin 1.5s linear infinite; } .cyber-loader::before { content: ''; position: absolute; top: 4px; left: 4px; right: 4px; bottom: 4px; background: #000; border-radius: 50%; } .cyber-loader::after { content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: inherit; border-radius: 50%; filter: blur(12px); opacity: 0.8; z-index: -1; } @keyframes spin { 100% { transform: rotate(360deg); } }
.gesture-ui { position:absolute; top:50%; transform:translateY(-50%); background:rgba(0,0,0,0.6); backdrop-filter:blur(10px); padding:15px 10px; border-radius:20px; display:flex; flex-direction:column; align-items:center; gap:10px; opacity:0; transition:opacity 0.2s; z-index:30; pointer-events:none; } .gesture-ui svg { width:24px; height:24px; fill:white; } .gesture-bar-bg { width:4px; height:100px; background:rgba(255,255,255,0.2); border-radius:2px; position:relative; overflow:hidden; } .gesture-bar-fill { position:absolute; bottom:0; width:100%; background:#38bdf8; border-radius:2px; transition:height 0.1s; box-shadow: 0 0 10px #38bdf8; }
.tap-zone { position:absolute; top:0; bottom:15%; width:35%; z-index:10; cursor:pointer; } .tap-left { left:0; } .tap-right { right:0; }
.ripple-fx { position:absolute; width:150px; height:150px; background:radial-gradient(circle, rgba(255,255,255,0.4) 0%, transparent 70%); border-radius:50%; transform:translate(-50%, -50%) scale(0); animation:rippleAnim 0.5s cubic-bezier(0.4, 0, 0.2, 1) forwards; pointer-events:none; z-index:15; } @keyframes rippleAnim { to { transform:translate(-50%, -50%) scale(4); opacity:0; } }
.skip-indicator { position:absolute; top:40%; background:rgba(0,0,0,0.7); backdrop-filter:blur(10px); color:white; padding:12px 24px; border-radius:30px; font-weight:bold; font-size:16px; opacity:0; pointer-events:none; transition:opacity 0.2s; display:flex; align-items:center; gap:8px; z-index:25; transform: translateY(-50%);} .skip-left { left:15%; } .skip-right { right:15%; }
.controls-overlay { position:absolute; inset:0; display:flex; flex-direction:column; justify-content:space-between; background:linear-gradient(to bottom, rgba(0,0,0,0.85) 0%, transparent 20%, transparent 80%, rgba(0,0,0,0.85) 100%); transition:opacity 0.15s ease-out; z-index:20; padding:20px 30px; pointer-events:none; opacity:0; } .controls-overlay.active { opacity:1; pointer-events:auto; }
.top-bar, .bottom-controls { display:flex; justify-content:space-between; align-items:center; width:100%; color:white; } .top-left { display:flex; align-items:center; gap:15px; cursor:pointer; } .top-right { display:flex; gap:20px; } 
.center-actions { position:absolute; top:50%; left:50%; transform:translate(-50%, -50%); display:flex; align-items:center; gap:50px; justify-content:center; pointer-events:auto; } .center-btn { background:rgba(0,0,0,0.5); backdrop-filter:blur(5px); border-radius:50%; padding:15px; cursor:pointer; display:flex; justify-content:center; align-items:center; transition:transform 0.1s, background 0.2s; } .center-btn:active { transform:scale(0.85); background:rgba(255,255,255,0.2); }
.progress-container { display:flex; align-items:center; gap:15px; width:100%; color:white; font-size:13px; font-weight:bold; margin-bottom:15px;} input[type=range] { -webkit-appearance:none; width:100%; background:transparent; height:4px; border-radius:2px; cursor:pointer; flex:1;} input[type=range]::-webkit-slider-runnable-track { width:100%; height:4px; background:rgba(255,255,255,0.3); border-radius:2px; } input[type=range]::-webkit-slider-thumb { -webkit-appearance:none; height:16px; width:16px; border-radius:50%; background:#38bdf8; margin-top:-6px; box-shadow:0 0 15px #38bdf8; transition:transform 0.1s;} input[type=range]::-webkit-slider-thumb:active { transform:scale(1.3); } svg { fill:currentColor; cursor:pointer; } .icon-btn { background:none; border:none; color:white; cursor:pointer; display:flex; align-items:center; justify-content:center; transition:transform 0.2s; } .icon-btn:active { transform: scale(0.8); }
.settings-overlay { position:absolute; inset:0; background:rgba(0,0,0,0.8); z-index:50; display:none; align-items:center; justify-content:center; backdrop-filter:blur(10px); } .settings-overlay.active { display:flex; pointer-events:auto;} .info-modal-box { background:linear-gradient(145deg, #0f172a, #1e293b); border-radius:20px; width:450px; max-width:90%; max-height:80vh; overflow-y:auto; box-shadow:0 20px 50px rgba(0,0,0,0.9); border:1px solid #334155; position:relative; padding:30px 25px; } .info-modal-close { position:absolute; top:15px; right:15px; background:rgba(255,255,255,0.1); border-radius:50%; padding:5px; cursor:pointer; } .rozha-title { font-family:'Rozha One',serif; font-size:26px; color:#38bdf8; text-align:center; margin-bottom:20px; border-bottom:1px solid #334155; padding-bottom:10px; } .settings-modal { background:#1e293b; border-radius:16px; width:320px; color:white; overflow:hidden; border:1px solid #334155; } .menu-item { padding:15px 20px; cursor:pointer; display:flex; justify-content:space-between; font-size:14px; border-bottom:1px solid #334155; } .menu-item.active-speed { color:#38bdf8; font-weight:bold; }
</style></head>
"""
CINEMA_HTML_PART2 = """<body>""" + OFFLINE_GAME_HTML + """<div class="video-container" id="videoContainer"><video id="videoPlayer" playsinline autoplay><source src="/stream/__ID__" type="video/mp4" /></video><div id="brightnessOverlay"></div><div id="loadingSpinner" class="loader-overlay"><div class="cyber-loader"></div></div>
<div class="tap-zone tap-left" id="zoneLeft"></div><div class="tap-zone tap-right" id="zoneRight"></div>
<div id="skipLeft" class="skip-indicator skip-left"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M11 18V6l-8.5 6 8.5 6zm.5-6l8.5 6V6l-8.5 6z"/></svg> 15s</div><div id="skipRight" class="skip-indicator skip-right">15s <svg viewBox="0 0 24 24" width="24" height="24"><path d="M4 18l8.5-6L4 6v12zm9-12v12l8.5-6L13 6z"/></svg></div>
<div id="gestureUI" class="gesture-ui" style="left:30px;"><svg id="gestureIcon" viewBox="0 0 24 24"></svg><div class="gesture-bar-bg"><div id="gestureBar" class="gesture-bar-fill" style="height:50%;"></div></div></div>
<div class="controls-overlay active" id="controls">
    <div class="top-bar"><div class="top-left" onclick="exitCinema()"><svg viewBox="0 0 24 24" width="28" height="28" fill="white"><path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/></svg><div style="display:flex; flex-direction:column; margin-left:10px;"><span style="font-family:'Rozha One',serif; font-weight:bold; font-size:18px;" class="truncate">__TITLE__</span><span style="font-size:11px; color:#38bdf8; letter-spacing:1px; font-weight:bold;">ULTRA HD PLAYER</span></div></div><div class="top-right"><button class="icon-btn" id="infoBtn"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/></svg></button><button class="icon-btn" id="gearBtn"><svg viewBox="0 0 24 24" width="24" height="24"><path d="M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.06-.94l2.03-1.58c.18-.14.23-.41.12-.61l-1.92-3.32c-.12-.22-.37-.29-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54c-.04-.24-.24-.41-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.56-1.62-.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.73 8.87c-.11.2-.07.47.12.61l2.03 1.58c-.04.3-.06.62-.06.94s.02.64.06.94l-2.03 1.58c-.18.14-.23.41-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .43-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.49-.12-.61l-2.03-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z"/></svg></button></div></div>
    <div class="center-actions"><div class="center-btn" onclick="skip(-15, event)"><svg viewBox="0 0 24 24" width="30" height="30" fill="white"><path d="M12 5V1L7 6l5 5V7c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6H4c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8z"/><text x="12" y="16" font-size="7" font-weight="bold" fill="white" text-anchor="middle">15</text></svg></div><div class="center-btn" id="playPauseCenter" style="padding:20px;" onclick="togglePlay(event)"><svg id="playIcon" viewBox="0 0 24 24" width="40" height="40" fill="white" style="display:none;"><path d="M8 5v14l11-7z"/></svg><svg id="pauseIcon" viewBox="0 0 24 24" width="40" height="40" fill="white"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg></div><div class="center-btn" onclick="skip(15, event)"><svg viewBox="0 0 24 24" width="30" height="30" fill="white"><path d="M4 13c0 4.42 3.58 8 8 8s8-3.58 8-8-3.58-8-8-8v-4l-5 5 5 5v-4c3.31 0 6 2.69 6 6s-2.69 6-6 6-6-2.69-6-6H4z"/><text x="12" y="16" font-size="7" font-weight="bold" fill="white" text-anchor="middle">15</text></svg></div></div>
    <div style="width:100%;"><div class="progress-container"><span id="currentTime">0:00</span><input type="range" id="progressBar" value="0" min="0" max="100" step="0.1"><span id="duration">0:00</span></div><div class="bottom-controls"><div style="display:flex; align-items:center; gap:20px; font-weight:bold;" onclick="toggleFit()" class="cursor-pointer active:scale-90 transition"><span id="fitText">FIT</span><svg viewBox="0 0 24 24" width="20" height="20"><path d="M18 8h-1V6c0-2.76-2.24-5-5-5S7 3.24 7 6v2H6c-1.1 0-2 .9-2 2v10c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V10c0-1.1-.9-2-2-2zM9 6c0-1.66 1.34-3 3-3s3 1.34 3 3v2H9V6zm9 14H6V10h12v10zm-6-3c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2z"/></svg></div><div style="background:rgba(56,189,248,0.2); border:1px solid rgba(56,189,248,0.4); padding:5px 15px; border-radius:20px; font-size:12px; color:#38bdf8; font-weight:800; letter-spacing:1px;">SECURED</div><svg viewBox="0 0 24 24" width="24" height="24" onclick="exitCinema()" class="active:scale-75 transition"><path d="M5 16h3v3h2v-5H5v2zm3-8H5v2h5V5H8v3zm6 11h2v-3h3v-2h-5v5zm2-11V5h-2v5h5V8h-3z"/></svg></div></div>
</div>
<div class="settings-overlay" id="settingsOverlay"><div class="settings-modal" id="settingsBox"><div style="padding:15px; border-bottom:1px solid #334155; font-weight:bold; display:flex; justify-content:space-between;">Playback Speed <svg id="closeSettings" viewBox="0 0 24 24" width="24" height="24" style="cursor:pointer;"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div><div id="speedOptions"><div class="menu-item" data-val="0.5">0.5x</div><div class="menu-item active-speed" data-val="1">1x Normal</div><div class="menu-item" data-val="1.25">1.25x</div><div class="menu-item" data-val="1.5">1.5x</div><div class="menu-item" data-val="2">2.0x</div></div></div></div>
<div class="settings-overlay" id="infoModalOverlay"><div class="info-modal-box" id="infoBox"><div class="info-modal-close" id="closeInfo"><svg viewBox="0 0 24 24" width="24" height="24" fill="white"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg></div><div class="rozha-title">Class Details</div><div style="font-family:'Rozha One',serif; font-size:16px; line-height:1.8; color:#cbd5e1; text-align:center; letter-spacing:0.5px;">__CAPTION__</div></div></div></div>
<script>
const vidId = "__ID__"; const urlParams = new URLSearchParams(window.location.search); const startTime = parseFloat(urlParams.get('t')) || parseFloat(localStorage.getItem('vid_'+vidId)) || 0;
const video=document.getElementById('videoPlayer'), controls=document.getElementById('controls'), playIcon=document.getElementById('playIcon'), pauseIcon=document.getElementById('pauseIcon'), progressBar=document.getElementById('progressBar'), currentTimeEl=document.getElementById('currentTime'), durationEl=document.getElementById('duration'), loader=document.getElementById('loadingSpinner'), brightnessOverlay=document.getElementById('brightnessOverlay'), gestureUI=document.getElementById('gestureUI'), gestureIcon=document.getElementById('gestureIcon'), gestureBar=document.getElementById('gestureBar');
async function forceLandscape() { try { let e = document.documentElement; if(e.requestFullscreen) await e.requestFullscreen(); if(screen.orientation && screen.orientation.lock) await screen.orientation.lock("landscape"); } catch(err){} video.play(); }
function exitCinema() { if(document.exitFullscreen) document.exitFullscreen(); if(screen.orientation && screen.orientation.unlock) screen.orientation.unlock(); window.location.href = '/player?id=__ID__#t=' + video.currentTime; }
video.addEventListener('loadedmetadata', () => { if(startTime > 0) video.currentTime = startTime; durationEl.textContent = formatTime(video.duration); forceLandscape(); });
const hideLoader = () => { loader.style.opacity = '0'; setTimeout(()=>loader.style.display='none', 300); };
video.addEventListener('canplay', hideLoader); video.addEventListener('playing', hideLoader); video.addEventListener('waiting', () => { loader.style.display='flex'; loader.style.opacity='1'; });
function formatTime(s) { let h=Math.floor(s/3600), m=Math.floor((s%3600)/60), sc=Math.floor(s%60); return (h>0?h+":":"")+(m<10?"0":"")+m+":"+(sc<10?"0":"")+sc; }
let hideTimer; function resetHideTimer() { clearTimeout(hideTimer); if(!video.paused) hideTimer = setTimeout(()=>controls.classList.remove('active'), 2500); }
function toggleControls(e) { if(e && (e.target.closest('.icon-btn') || e.target.closest('.center-btn') || e.target.tagName === 'INPUT' || e.target.closest('#settingsOverlay'))) return; if(controls.classList.contains('active')) { controls.classList.remove('active'); clearTimeout(hideTimer); } else { controls.classList.add('active'); resetHideTimer(); } }
let lastTap = 0, tapTimer, lastTapX=0;
document.getElementById('videoContainer').addEventListener('pointerup', (e) => {
    if(e.target.tagName==='INPUT' || e.target.closest('.center-actions') || e.target.closest('.bottom-controls') || e.target.closest('.top-bar') || e.target.closest('.settings-overlay')) return;
    let now = Date.now(), x = e.clientX; let isEdge = x < window.innerWidth * 0.3 || x > window.innerWidth * 0.7;
    if(now - lastTap < 300 && isEdge && Math.abs(x - lastTapX) < 100) { clearTimeout(tapTimer); let isRight = x > window.innerWidth / 2; skip(isRight ? 15 : -15, e, true); lastTap = 0; } 
    else { lastTap = now; lastTapX = x; tapTimer = setTimeout(() => { toggleControls(e); forceLandscape(); }, 300); }
});
window.skip = function(sec, e, isDoubleTap=false) { if(e) e.stopPropagation(); video.currentTime = Math.max(0, Math.min(video.duration, video.currentTime + sec)); controls.classList.add('active'); resetHideTimer(); if(isDoubleTap && e) { showRipple(e.clientX, e.clientY); let ind = sec > 0 ? `<div class="skip-indicator skip-right" style="opacity:1;position:absolute;top:40%;right:15%;background:rgba(0,0,0,0.7);color:white;padding:12px 24px;border-radius:30px;font-weight:bold;z-index:25;">15s <svg viewBox="0 0 24 24" width="20" height="20" fill="white" style="display:inline;"><path d="M4 18l8.5-6L4 6v12zm9-12v12l8.5-6L13 6z"/></svg></div>` : `<div class="skip-indicator skip-left" style="opacity:1;position:absolute;top:40%;left:15%;background:rgba(0,0,0,0.7);color:white;padding:12px 24px;border-radius:30px;font-weight:bold;z-index:25;"><svg viewBox="0 0 24 24" width="20" height="20" fill="white" style="display:inline;"><path d="M11 18V6l-8.5 6 8.5 6zm.5-6l8.5 6V6l-8.5 6z"/></svg> 15s</div>`; document.getElementById('videoContainer').insertAdjacentHTML('beforeend', ind); setTimeout(()=>{ let el = document.querySelectorAll('.skip-indicator'); if(el.length>0) el[el.length-1].remove(); }, 500); } }
function showRipple(x, y) { let circle = document.createElement('div'); circle.className='ripple-fx'; circle.style.left=x+'px'; circle.style.top=y+'px'; document.getElementById('videoContainer').appendChild(circle); setTimeout(()=>circle.remove(), 500); }
window.togglePlay = function(e) { if(e) e.stopPropagation(); video.paused ? video.play() : video.pause(); resetHideTimer(); controls.classList.add('active'); }
video.addEventListener('play', ()=>{ playIcon.style.display='none'; pauseIcon.style.display='block'; resetHideTimer(); });
video.addEventListener('pause', ()=>{ playIcon.style.display='block'; pauseIcon.style.display='none'; controls.classList.add('active'); clearTimeout(hideTimer); });
video.addEventListener('timeupdate', ()=>{ if(!video.duration)return; let v=(video.currentTime/video.duration)*100; progressBar.value=v; currentTimeEl.textContent=formatTime(video.currentTime); progressBar.style.background=`linear-gradient(to right, #38bdf8 ${v}%, rgba(255,255,255,0.3) ${v}%)`; localStorage.setItem('vid_'+vidId, video.currentTime);});
progressBar.addEventListener('input', (e)=> { video.currentTime=(e.target.value/100)*video.duration; resetHideTimer(); });
window.toggleFit = function() { video.classList.toggle('video-fill'); document.getElementById('fitText').innerText = video.classList.contains('video-fill') ? 'FILL' : 'FIT'; resetHideTimer(); }
function getPointerY(e) { return e.touches ? e.touches[0].clientY : e.clientY; } function getPointerX(e) { return e.touches ? e.touches[0].clientX : e.clientX; }
let startY=0, startX=0, isSwiping=false, swipeType='', initVol=0, currentBright=1, initBright=1;
function startGesture(e) { if(e.touches && e.touches.length!==1)return; if(e.target.closest('.controls-overlay.active')) return; startX=getPointerX(e); startY=getPointerY(e); isSwiping=false; }
function moveGesture(e) {
    if((e.touches && e.touches.length!==1) || e.target.closest('.controls-overlay.active')) return; 
    let curX=getPointerX(e), curY=getPointerY(e), dx=curX-startX, dy=startY-curY;
    if(!isSwiping && Math.abs(dy)>20 && Math.abs(dy)>Math.abs(dx)) {
        isSwiping=true; initVol=video.volume;
        if(startX > window.innerWidth/2) { swipeType='vol'; gestureUI.style.left='auto'; gestureUI.style.right='30px'; gestureIcon.innerHTML='<path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>'; }
        else { swipeType='bri'; gestureUI.style.right='auto'; gestureUI.style.left='30px'; gestureIcon.innerHTML='<path d="M12 7c-2.76 0-5 2.24-5 5s2.24 5 5 5 5-2.24 5-5-2.24-5-5-5zM2 13h2c.55 0 1-.45 1-1s-.45-1-1-1H2c-.55 0-1 .45-1 1s.45 1 1 1zM11 2v2c0 .55.45 1 1 1s1-.45 1-1V2c0-.55-.45-1-1-1s-1 .45-1 1zm0 18v2c0 .55.45 1 1 1s1-.45 1-1v-2c0-.55-.45-1-1-1s-1 .45-1 1zM5.99 4.58c-.39-.39-1.03-.39-1.41 0-.39.39-.39 1.03 0 1.41l1.06 1.06c.39.39 1.03.39 1.41 0 .39-.39.39-1.03 0-1.41L5.99 4.58zm12.37 12.37c-.39-.39-1.03-.39-1.41 0-.39.39-.39 1.03 0 1.41l1.06 1.06c.39.39 1.03.39 1.41 0 .39-.39.39-1.03 0-1.41l-1.06-1.06zm1.06-10.96c.39-.39.39-1.03 0-1.41-.39-.39-1.03-.39-1.41 0l-1.06 1.06c-.39.39-.39 1.03 0 1.41.39.39 1.03.39 1.41 0l1.06-1.06zM7.05 18.36c.39-.39.39-1.03 0-1.41-.39-.39-1.03-.39-1.41 0l-1.06 1.06c-.39.39-.39 1.03 0 1.41.39.39 1.03.39 1.41 0l1.06-1.06z"/>'; }
        gestureUI.style.opacity=1;
    }
    if(isSwiping) { let change = dy/(window.innerHeight*0.6); if(swipeType==='vol') { let v=Math.max(0,Math.min(1,initVol+change)); video.volume=v; gestureBar.style.height=(v*100)+'%'; } else { currentBright=Math.max(0.1,Math.min(1,initBright+change)); brightnessOverlay.style.opacity=1-currentBright; gestureBar.style.height=(currentBright*100)+'%'; } }
}
function endGesture(e) { if(isSwiping) { isSwiping=false; if(swipeType==='bri') initBright=currentBright; setTimeout(()=>gestureUI.style.opacity=0, 300); } }
let vc = document.getElementById('videoContainer'); vc.addEventListener('touchstart', startGesture); vc.addEventListener('touchmove', moveGesture); window.addEventListener('touchend', endGesture); vc.addEventListener('mousedown', startGesture); vc.addEventListener('mousemove', moveGesture); window.addEventListener('mouseup', endGesture);
document.getElementById('gearBtn').onclick = (e)=>{ e.stopPropagation(); document.getElementById('settingsOverlay').classList.add('active'); controls.classList.remove('active'); clearTimeout(hideTimer); };
document.getElementById('closeSettings').onclick = ()=>{ document.getElementById('settingsOverlay').classList.remove('active'); resetHideTimer(); controls.classList.add('active');};
document.getElementById('infoBtn').onclick = (e)=>{ e.stopPropagation(); document.getElementById('infoModalOverlay').classList.add('active'); controls.classList.remove('active'); clearTimeout(hideTimer); video.pause(); };
document.getElementById('closeInfo').onclick = ()=>{ document.getElementById('infoModalOverlay').classList.remove('active'); resetHideTimer(); controls.classList.add('active');};
document.querySelectorAll('.menu-item').forEach(opt => { opt.onclick = function(e) { e.stopPropagation(); video.playbackRate = parseFloat(this.dataset.val); document.querySelectorAll('.menu-item').forEach(o => o.classList.remove('active-speed')); this.classList.add('active-speed'); document.getElementById('settingsOverlay').classList.remove('active'); resetHideTimer(); controls.classList.add('active'); }; });
</script></body></html>"""

@routes.get('/')
async def index_page(request): return web.Response(text=HOME_HTML_A + HOME_HTML_B, content_type='text/html')

@routes.get('/thumb/{id}')
async def serve_thumbnail(request):
    class_id = request.match_info['id']
    if class_id in thumb_cache: return web.Response(body=thumb_cache[class_id], content_type='image/jpeg')
    try:
        msg = await client.get_messages(CHANNEL_USERNAME, ids=get_real_id(class_id))
        if msg and getattr(msg, 'media', None):
            t = await client.download_media(msg.media, file=bytes, thumb=-1)
            if t:
                thumb_cache[class_id] = t
                return web.Response(body=t, content_type='image/jpeg')
    except: pass
    raise web.HTTPFound('https://via.placeholder.com/300x200.png?text=No+Preview')

@routes.get('/player')
async def old_player_page(request):
    class_id = request.query.get('id', '1')
    msg_id = get_real_id(class_id)
    caption_text = "Details unavailable."
    try:
        msg = await client.get_messages(CHANNEL_USERNAME, ids=msg_id)
        if msg and msg.message: caption_text = msg.message.replace('\n', '<br>')
    except: pass
    html = STANDARD_PLAYER_HTML_A + STANDARD_PLAYER_HTML_B.replace("__ID__", str(class_id)).replace("__CAPTION__", caption_text)
    return web.Response(text=html, content_type='text/html')

@routes.get('/cinema')
async def cinema_page(request):
    class_id = request.query.get('id', '1')
    msg_id = get_real_id(class_id)
    caption_text = "Details unavailable."
    topic_title = f"🏷️ Class {class_id}"
    try:
        msg = await client.get_messages(CHANNEL_USERNAME, ids=msg_id)
        if msg and msg.message:
            lines =[line.strip() for line in msg.message.split('\n') if line.strip()]
            for i, line in enumerate(lines):
                if "अवधि" in line or "duration" in line.lower():
                    if i > 0: topic_title = lines[i-1]
                    break
            caption_text = msg.message.replace('\n', '<br>')
    except: pass
    final_html = CINEMA_HTML_PART1 + CINEMA_HTML_PART2
    final_html = final_html.replace("__TITLE__", topic_title).replace("__ID__", str(class_id)).replace("__CAPTION__", caption_text)
    return web.Response(text=final_html, content_type='text/html')

@routes.get('/stream/{id}')
async def stream_video(request):
    try:
        class_id = request.match_info['id']
        msg_id = get_real_id(class_id)
        msg = await client.get_messages(CHANNEL_USERNAME, ids=msg_id)
        if not msg or not msg.media: return web.Response(status=404)
        file_size = msg.file.size
        range_header = request.headers.get('Range')
        from_bytes, until_bytes = 0, file_size - 1
        if range_header:
            try: bytes_range = range_header.replace('bytes=', '').split('-'); from_bytes = int(bytes_range[0]); until_bytes = int(bytes_range[1]) if len(bytes_range)>1 and bytes_range[1] else until_bytes
            except: pass
        chunk_size = (until_bytes - from_bytes) + 1
        resp = web.StreamResponse(status=206, headers={'Content-Type':'video/mp4','Content-Range':f'bytes {from_bytes}-{until_bytes}/{file_size}','Accept-Ranges':'bytes','Content-Length':str(chunk_size)})
        await resp.prepare(request)
        async for chunk in client.iter_download(msg.media, offset=from_bytes, request_size=512*1024):
            try: await resp.write(chunk)
            except: break
            from_bytes += len(chunk)
            if from_bytes > until_bytes: break
        return resp
    except: return web.Response(status=500)

async def main():
    while True:
        try: await client.start(); break
        except Exception as e: print(f"Connecting... {e}"); await asyncio.sleep(5)
    app = web.Application()
    app.add_routes(routes)
    cors = aiohttp_cors.setup(app, defaults={"*": aiohttp_cors.ResourceOptions(allow_credentials=True, expose_headers="*", allow_headers="*")})
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    print(f"🚀 ULTRA PREMIUM APP LIVE ON PORT {port}")
    await client.run_until_disconnected()

if __name__ == '__main__':
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try: loop.run_until_complete(main())
    except KeyboardInterrupt: pass
