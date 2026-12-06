// Test de la manette sur la page web de l'aperçu : une fausse manette (disposition standard, comme une DualSense)
// remplace navigator.getGamepads. node outils/test_manette_web.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const RACINE = path.join(__dirname, '..', 'apercu-jeu');
const types = { '.html': 'text/html', '.json': 'application/json', '.png': 'image/png' };
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 1000 } });
  await p.route('http://apercu.test/**', r => {
    const f = path.join(RACINE, new URL(r.request().url()).pathname);
    if (fs.existsSync(f)) r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) });
    else r.fulfill({ status: 404, body: '' });
  });
  await p.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await p.addInitScript(() => {
    window.__pad = { boutons: new Array(17).fill(0), axes: [0, 0, 0, 0], vibrations: 0 };
    navigator.getGamepads = () => [{ id: 'DualSense (faux)', mapping: 'standard', connected: true,
      buttons: window.__pad.boutons.map(v => ({ pressed: v > 0.5, value: v })), axes: window.__pad.axes,
      vibrationActuator: { playEffect: () => { window.__pad.vibrations++; return Promise.resolve('complete'); } } }];
  });
  const err = []; p.on('pageerror', e => err.push(e.message));
  await p.goto('http://apercu.test/web/index.html'); await p.waitForTimeout(800);
  const etat = () => p.evaluate(() => ['nom', 'vit'].map(i => document.getElementById(i).textContent).join(' | '));
  const bouton = (i, v) => p.evaluate(([i, v]) => { window.__pad.boutons[i] = v; }, [i, v]);
  const axe = (i, v) => p.evaluate(([i, v]) => { window.__pad.axes[i] = v; }, [i, v]);
  const log = [];
  await axe(0, 0.9); await p.waitForTimeout(500); log.push('joystick à droite (marche): ' + await etat());
  await bouton(7, 1); await p.waitForTimeout(500); log.push('+ R2 (course): ' + await etat());
  await bouton(7, 0); await axe(0, 0); await p.waitForTimeout(700); log.push('lâché: ' + await etat());
  await axe(0, 0.15); await p.waitForTimeout(300); log.push('joystick à peine poussé (zone morte): ' + await etat());
  await axe(0, 0);
  await bouton(0, 1); await p.waitForTimeout(150); log.push('croix (saut): ' + await etat());
  await bouton(0, 0); await p.waitForTimeout(900);
  await bouton(2, 1); await p.waitForTimeout(60); await bouton(2, 0); await p.waitForTimeout(40); log.push('carré (estoc): ' + await etat());
  await p.waitForTimeout(700);
  await bouton(1, 1); await p.waitForTimeout(250); log.push('rond tenu (garde): ' + await etat());
  await bouton(1, 0); await p.waitForTimeout(600);
  await bouton(0, 1); await p.waitForTimeout(250); await bouton(0, 0); await p.waitForTimeout(100);
  await axe(1, 0.9); await bouton(0, 1); await p.waitForTimeout(50); await bouton(0, 0); await axe(1, 0);
  await p.waitForTimeout(120); log.push('en l\'air, bas + croix (plongeante): ' + await etat());
  await p.waitForTimeout(500); log.push('impact: ' + await etat());
  await p.waitForTimeout(800);
  await bouton(0, 1); await p.waitForTimeout(250); await bouton(0, 0); await p.waitForTimeout(100);
  await axe(1, 0.3); await bouton(0, 1); await p.waitForTimeout(50); await bouton(0, 0); await axe(1, 0);
  await p.waitForTimeout(120); log.push('bas à peine poussé + croix (pas de plongeante): ' + await etat());
  await p.waitForTimeout(800);
  await bouton(0, 1); await p.waitForTimeout(250); await bouton(0, 0); await p.waitForTimeout(100);
  await bouton(0, 1); await p.waitForTimeout(50); await axe(1, 0.9); await p.waitForTimeout(50); await bouton(0, 0); await axe(1, 0);
  await p.waitForTimeout(80); log.push('croix puis bas 50 ms après (plongeante): ' + await etat());
  await p.waitForTimeout(1300);
  await bouton(0, 1); await p.waitForTimeout(250); await bouton(0, 0); await p.waitForTimeout(100);
  await axe(1, 0.9); await bouton(2, 1); await p.waitForTimeout(50); await bouton(2, 0); await axe(1, 0);
  await p.waitForTimeout(80); log.push('en l\'air, bas + carré (plongeante): ' + await etat());
  log.push('vibrations: ' + await p.evaluate(() => window.__pad.vibrations));
  console.log(log.join('\n')); console.log('erreurs', err);
  await b.close();
})();
