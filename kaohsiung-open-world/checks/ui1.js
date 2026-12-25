// node ui1.js zone width height touch : start screen, HUD, each menu tab; reports sideways overflow and clipped controls
const { open } = require('./t.js'); const sharp = null; const fs = require('fs');
(async () => { const [, , z, w, h, t] = process.argv; const { b, p, err, sec } = await open(z, { vp: { width: +w, height: +h }, touch: t === '1' }); const pre = `u-${z}-${w}`; const shots = [];
  const chk = n => p.evaluate(n => { const W = innerWidth, o = []; if (document.documentElement.scrollWidth > W + 1) o.push('PAGE ' + document.documentElement.scrollWidth); for (const e of document.querySelectorAll('button,h1,h2,h3,h4,p,canvas,.card,.row')) { const r = e.getBoundingClientRect(); if (!r.width || !r.height || getComputedStyle(e).visibility === 'hidden') continue; let q = e, sc = false; while (q = q.parentElement) { const s = getComputedStyle(q); if (/(auto|scroll)/.test(s.overflowX) && q.scrollWidth > q.clientWidth + 1) sc = true; } if (!sc && (r.right > W + 1 || r.left < -1)) o.push(e.tagName + '.' + e.className + ':' + (e.textContent || e.id).slice(0, 14) + ' ' + Math.round(r.left) + '-' + Math.round(r.right)); if (e.tagName === 'BUTTON' && e.scrollWidth > e.clientWidth + 2) o.push('CLIP ' + e.textContent.slice(0, 16)); } return n + ': ' + [...new Set(o)].slice(0, 8).join(' | '); }, n);
  const shot = async n => { const f = `${pre}-${n}.jpg`; await p.screenshot({ path: f, type: 'jpeg', quality: 70 }); shots.push(f); console.log(await chk(n)); };
  console.log(z, w, 'ready', sec.toFixed(1)); await shot('start');
  await p.evaluate(() => { document.getElementById('start').hidden = true; GAME.start('free'); for (let i = 0; i < 20; i++) GAME.frame(1 / 30); }); await p.waitForTimeout(1500); await shot('hud');
  for (const k of ['mode', 'veh', 'map', 'char', 'set', 'help', 'court', 'arms', 'mat']) { await p.evaluate(k => UI.open(k), k); await p.waitForTimeout(900); await shot(k); }
  console.log(JSON.stringify(err)); await b.close();
  const { execFileSync } = require('child_process'); execFileSync('python3', ['-c', `
import sys
from PIL import Image
f=sys.argv[2:]; im=[Image.open(x) for x in f]; n=${+w > 700 ? 3 : 6}; w,h=im[0].size; s=${+w > 700 ? .55 : .8}; w=int(w*s); h=int(h*s); r=(len(im)+n-1)//n; o=Image.new('RGB',(w*n,h*r))
for i,a in enumerate(im): o.paste(a.resize((w,h)),(i%n*w,i//n*h))
o.save(sys.argv[1],quality=82)`, `${pre}.jpg`, ...shots]); })();
