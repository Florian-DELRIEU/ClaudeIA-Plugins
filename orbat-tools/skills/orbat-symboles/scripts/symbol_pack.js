#!/usr/bin/env node
// symbol_pack.js — packs de symboles personnalisés pour orbat-mapper.app, un fichier par « univers ».
//
// Un pack est un fichier de scénario ORBAT Mapper (.json) dont settings.customSymbols contient,
// pour chaque type d'unité, une variante par identité (ami, ennemi, neutre, inconnu) et par échelon.
// Les cadres et marques d'échelon sont dessinés par milsymbol (même bibliothèque que le site) ;
// l'icône vient d'un SVG exporté de symbol.army (format « MSS/MilX-Export to SVG »).
//
// Commandes :
//   add     <pack.json> <symbole.svg> --name "Nom" --entity 121102 [--set 10] [--slug s]
//           [--identities F,H,N,U] [--echelons all|00,14,15,...] [--direct]
//   list    <pack.json>
//   remove  <pack.json> <slug>
//   rebuild <pack.json>              régénère tout depuis les sources conservées dans le pack
//   sheet   <pack.json> <planche.png> planche de contrôle (rendu comme sur la carte)
//
// Prérequis : node, playwright (préinstallé), milsymbol 3.0.5 :
//   npm install --prefix <dossier de travail> milsymbol@3.0.5
//   puis lancer avec NODE_PATH=<dossier de travail>/node_modules
"use strict";
const fs = require("fs");
const path = require("path");

function need(mod) {
  try { return require(mod); } catch (e) {
    console.error(`Module « ${mod} » introuvable. ` + (mod === "milsymbol"
      ? "Installer : npm install --prefix <dossier> milsymbol@3.0.5, puis NODE_PATH=<dossier>/node_modules"
      : "Playwright doit être installé."));
    process.exit(2);
  }
}
const ms = need("milsymbol");

// ---------------------------------------------------------------- constantes
const IDENT = { F: ["3", "Ami"], H: ["6", "Ennemi"], N: ["4", "Neutre"], U: ["1", "Inconnu"] };
const ECH = { "00": "sans échelon", 11: "Équipe Ø", 12: "Groupe •", 13: "Section US ••",
  14: "Section/Peloton •••", 15: "Compagnie", 16: "Bataillon", 17: "Régiment", 18: "Brigade",
  21: "Division", 22: "Corps", 23: "Armée", 24: "Groupe d'armées" };
const ALL_ECH = Object.keys(ECH).sort();
// Carré commun à toutes les variantes (mesuré sur milsymbol 3.0.5, cadres 2525D/APP-6D,
// identités F/H/N/U, échelons 00→24) : le cadre est toujours au même endroit.
const BOX = { x: 4, y: -16, side: 192 };
const ANCHOR = [+((100 - BOX.x) / BOX.side).toFixed(4), +((100 - BOX.y) / BOX.side).toFixed(4)];
// Zone sûre de l'icône autour du centre du cadre (tient dans le losange ennemi).
const SAFE = { dx: 44, dy: 42, diag: 66 };
const SEP = "--";

// ---------------------------------------------------------------- utilitaires
const slugify = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "")
  .replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "").toLowerCase();
const b64 = (s) => Buffer.from(s, "utf8").toString("base64");
const unb64 = (s) => Buffer.from(s, "base64").toString("utf8");
const dataUrl = (svg) => "data:image/svg+xml;base64," + b64(svg);

function parseArgs(argv) {
  const pos = [], opt = {};
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith("--")) {
      const k = argv[i].slice(2);
      if (i + 1 < argv.length && !argv[i + 1].startsWith("--")) opt[k] = argv[++i]; else opt[k] = true;
    } else pos.push(argv[i]);
  }
  return { pos, opt };
}

function frameSvg(id, ech, set) {
  const sidc = `100${IDENT[id][0]}${set}00${ech}0000000000`;
  const svg = new ms.Symbol(sidc, { size: 100 }).asSVG();
  const body = svg.replace(/^<svg[^>]*>/, "").replace(/<\/svg>$/, "");
  const framePath = (body.match(/<path d="([^"]+)"/) || [])[1];
  return { body, framePath };
}

// ---------------------------------------------------------------- analyse du SVG symbol.army
async function analyseMss(svgText) {
  if (!/MSS\/MilX-Export/.test(svgText) || !/id="eg0"/.test(svgText))
    throw new Error("Ce SVG ne vient pas de symbol.army (export « MSS/MilX-Export to SVG » attendu).");
  const [vbX, vbY, vbW, vbH] = svgText.match(/viewBox="([^"]+)"/)[1].split(/[\s,]+/).map(Number);
  const { chromium } = need("playwright");
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    const big = svgText.replace(/width="[^"]+"\s+height="[^"]+"/, `width="${vbW}" height="${vbH}"`);
    await page.setContent(`<body style="margin:0">${big}</body>`);
    return await page.evaluate(([vbX, vbY]) => {
      const root = document.querySelector("svg");
      const r0 = root.getBoundingClientRect();
      const box = (el) => { const r = el.getBoundingClientRect();
        return { x: r.x - r0.x + vbX, y: r.y - r0.y + vbY, w: r.width, h: r.height }; };
      const eg = root.querySelector("#eg0");
      const frameEl = eg.querySelector("rect, polygon, path, ellipse, circle");
      const iconEl = eg.querySelector("g[mask]");
      const children = iconEl ? [...iconEl.children].map((c) => ({ html: c.outerHTML, box: box(c) })) : [];
      return { frameTag: frameEl.tagName, frame: box(frameEl), children };
    }, [vbX, vbY]);
  } finally { await browser.close(); }
}

// ---------------------------------------------------------------- construction des variantes
function buildType(src, meta) {
  const { analysis: m, svg } = src;
  if (m.frameTag !== "rect") throw new Error("Cadre non rectangulaire : exporter le symbole en identité « Friend ».");
  if (!m.children.length) throw new Error("Aucune icône trouvée dans le symbole.");
  const F = m.frame, fcx = F.x + F.w / 2, fcy = F.y + F.h / 2;
  const s = (150 / F.w + 100 / F.h) / 2; // unités milsymbol par unité du SVG source
  const tol = 0.03 * F.w;
  const spans = (b) => b.x <= F.x + tol || b.x + b.w >= F.x + F.w - tol;
  const central = m.children.filter((c) => !spans(c.box));
  const spanning = m.children.filter((c) => spans(c.box));
  // Réduction des éléments centraux pour tenir dans la zone sûre (position relative conservée).
  let fit = 1;
  for (const c of central) {
    const b = c.box;
    const L = (fcx - b.x) * s, R = (b.x + b.w - fcx) * s, T = (fcy - b.y) * s, B = (b.y + b.h - fcy) * s;
    const dx = Math.max(L, R), dy = Math.max(T, B);
    fit = Math.min(fit, SAFE.dx / dx, SAFE.dy / dy, SAFE.diag / (dx + dy));
  }
  const style = (svg.match(/<style[^>]*>([\s\S]*?)<\/style>/) || [, ""])[1];
  const scope = (pfx, k) => style.replace(/\.([A-Za-z]+\d*)\s*\{/g, `.${pfx}$1{`)
    .replace(/stroke-width:\s*([\d.]+)/g, (_, w) => `stroke-width:${(Number(w) * k).toFixed(1)}`);
  const reclass = (html, pfx) => html.replace(/class="([A-Za-z]+\d*)"/g, `class="${pfx}$1"`);
  const T = (k) => `translate(100 100) scale(${(s * k).toFixed(6)}) translate(${(-fcx).toFixed(2)} ${(-fcy).toFixed(2)})`;
  const iconFor = (framePath) =>
    `<style>${scope("c", 1 / fit)}${scope("s", 1)}</style>` +
    (spanning.length ? `<clipPath id="fc"><path d="${framePath}"/></clipPath><g clip-path="url(#fc)"><g transform="${T(1)}">${spanning.map((c) => reclass(c.html, "s")).join("")}</g></g>` : "") +
    (central.length ? `<g transform="${T(fit)}">${central.map((c) => reclass(c.html, "c")).join("")}</g>` : "");

  const out = [];
  for (const id of meta.identities) for (const e of meta.echelons) {
    const { body, framePath } = frameSvg(id, e, meta.set);
    const icon = `<g class="custom-icon">${iconFor(framePath)}</g>`;
    const i = body.indexOf('<g transform="translate'); // groupe de la marque d'échelon
    const full = i >= 0 ? body.slice(0, i) + icon + body.slice(i) : body + icon;
    const variant = `<svg xmlns="http://www.w3.org/2000/svg" width="${BOX.side}" height="${BOX.side}" viewBox="${BOX.x} ${BOX.y} ${BOX.side} ${BOX.side}">${full}</svg>`;
    const sidc = `100${IDENT[id][0]}${meta.set}00${e}${meta.entity}0000`;
    out.push({ id: [meta.pack, meta.slug, `${id.toLowerCase()}-${e}`].join(SEP),
      name: `${meta.name} — ${IDENT[id][1]} — ${ECH[e]}`, src: dataUrl(variant), sidc, anchor: ANCHOR });
  }
  if (meta.direct) {
    const side = F.w * 170 / 150;
    const direct = svg.replace(/<g><use [^>]*filter[^>]*\/><\/g>/, "")
      .replace(/width="[^"]+"\s+height="[^"]+"\s+viewBox="[^"]+"/, `width="${Math.round(side / 20)}" height="${Math.round(side / 20)}" viewBox="${(fcx - side / 2).toFixed(1)} ${(fcy - side / 2).toFixed(1)} ${side.toFixed(1)} ${side.toFixed(1)}"`)
      .replace(/<g mask="url\(#cr0\)">/, "<g>");
    out.unshift({ id: [meta.pack, meta.slug, "original"].join(SEP), name: `${meta.name} — original symbol.army`,
      src: dataUrl(direct), sidc: `1003${meta.set}0000${meta.entity}0000` });
  }
  return { symbols: out, stats: { fit: +fit.toFixed(3), central: central.length, spanning: spanning.length } };
}

// ---------------------------------------------------------------- fichier de pack
function emptyPack(packName) {
  const now = new Date().toISOString();
  return {
    id: `pack-symboles-${slugify(packName)}`, type: "ORBAT-mapper", version: "3.7.0",
    meta: { createdDate: now, lastModifiedDate: now },
    name: `Pack de symboles — ${packName}`, startTime: "2026-01-01T00:00:00+01:00", timeZone: "Europe/Paris",
    symbologyStandard: "app6d",
    description: `Pack de symboles personnalisés « ${packName} » (généré par orbat-tools/orbat-symboles). ` +
      "Pour l'ajouter à un scénario : File > Import data… > ce fichier > Symbols. " +
      "Le camp « Aperçu » montre le rendu ; il n'est pas nécessaire. " +
      "Ne pas éditer ce fichier dans orbat-mapper : il est régénéré par le script.",
    sides: [], layerStack: [], events: [], equipment: [], personnel: [], supplyCategories: [],
    settings: { rangeRingGroups: [], statuses: [], supplyClasses: [], supplyUoMs: [],
      map: { baseMapId: "osm" }, symbolFillColors: [], customSymbols: [] },
    symbolPack: { name: packName, generator: "orbat-tools/orbat-symboles symbol_pack.js",
      milsymbol: ms.version || "3.0.5", types: [] },
  };
}

function loadPack(file) {
  if (!fs.existsSync(file)) return emptyPack(path.basename(file).replace(/\.json$/i, ""));
  const p = JSON.parse(fs.readFileSync(file, "utf8"));
  if (!p.symbolPack) throw new Error("Ce fichier n'est pas un pack de symboles (clé symbolPack absente).");
  return p;
}

function preview(pack) {
  // Un ami (compagnie) et un ennemi (bataillon) par type, en grille près de Toulouse.
  const pick = (t, id, e) => pack.settings.customSymbols.find((x) => x.id === [pack.symbolPack.packSlug, t.slug, `${id}-${e}`].join(SEP))
    || pack.settings.customSymbols.find((x) => x.id.startsWith([pack.symbolPack.packSlug, t.slug, id].join(SEP)));
  const units = [];
  pack.symbolPack.types.forEach((t, i) => {
    for (const [id, e, dx] of [["f", "15", 0], ["h", "16", 0.12]]) {
      const s = pick(t, id, e); if (!s) continue;
      const uid = `apercu-${t.slug}-${id}`;
      units.push({ id: uid, name: s.name, shortName: t.name.slice(0, 12), sidc: `custom1:${s.sidc}:${s.id}`, subUnits: [],
        state: [{ id: uid + "-s0", t: pack.startTime, location: [+(1.2 + dx + (i % 4) * 0.3).toFixed(3), +(43.7 - Math.floor(i / 4) * 0.12).toFixed(3)] }] });
    }
  });
  pack.sides = units.length ? [{ id: "apercu", name: "Aperçu", standardIdentity: "3",
    groups: [{ id: "apercu-g", name: "Aperçu du pack", subUnits: units }] }] : [];
}

function savePack(file, pack) {
  pack.meta.lastModifiedDate = new Date().toISOString();
  pack.settings.customSymbols = pack.symbolPack.types.flatMap((t) => t._symbols || []);
  preview(pack);
  const clean = JSON.parse(JSON.stringify(pack, (k, v) => (k === "_symbols" ? undefined : v)));
  fs.writeFileSync(file, JSON.stringify(clean, null, 1));
}

async function rebuildAll(pack) {
  for (const t of pack.symbolPack.types) {
    const svg = unb64(t.sourceSvg);
    const analysis = await analyseMss(svg);
    const r = buildType({ svg, analysis }, { ...t, pack: pack.symbolPack.packSlug });
    t._symbols = r.symbols; t.stats = r.stats;
  }
}

// ---------------------------------------------------------------- planche de contrôle
async function sheet(pack, outPng) {
  const S = 36, D = 1.7 * S; // rendu orbat-mapper : carré de 1,7 × taille de base
  const syms = pack.settings.customSymbols;
  let h = `<html><body style="font:11px sans-serif;background:#e8e8e8;margin:8px"><h3 style="margin:4px">${pack.name}</h3>`;
  for (const t of pack.symbolPack.types) {
    h += `<p style="margin:10px 4px 2px"><b>${t.name}</b> — slug <code>${t.slug}</code>, entité ${t.set}/${t.entity}, réduction ${t.stats?.fit}</p><table cellpadding="2"><tr><td></td>${t.echelons.map((e) => `<td>${e}</td>`).join("")}</tr>`;
    for (const id of t.identities) {
      h += `<tr><td>${id}</td>`;
      for (const e of t.echelons) {
        const s = syms.find((x) => x.id === [pack.symbolPack.packSlug, t.slug, `${id.toLowerCase()}-${e}`].join(SEP));
        const a = s.anchor;
        h += `<td><div style="position:relative;width:${D}px;height:${D}px;background:#fff">` +
          `<img src="${s.src}" style="width:${D}px;height:${D}px">` +
          `<div style="position:absolute;left:${a[0] * D - 3}px;top:${a[1] * D}px;width:6px;height:1px;background:red"></div>` +
          `<div style="position:absolute;left:${a[0] * D}px;top:${a[1] * D - 3}px;width:1px;height:6px;background:red"></div></div></td>`;
      }
      h += "</tr>";
    }
    h += "</table>";
  }
  const { chromium } = need("playwright");
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1000, height: 400 } });
  await page.setContent(h + "</body></html>");
  await page.screenshot({ path: outPng, fullPage: true });
  await browser.close();
}

// ---------------------------------------------------------------- CLI
(async () => {
  const [cmd, ...rest] = process.argv.slice(2);
  const { pos, opt } = parseArgs(rest);
  const file = pos[0];
  if (!cmd || !file) { console.error(fs.readFileSync(__filename, "utf8").split("\n").slice(1, 19).join("\n")); process.exit(1); }
  const pack = loadPack(file);
  pack.symbolPack.packSlug = pack.symbolPack.packSlug || slugify(pack.symbolPack.name);

  if (cmd === "add") {
    const svgFile = pos[1];
    if (!svgFile || !opt.name || !/^\d{6}$/.test(String(opt.entity || "")))
      throw new Error("Usage : add <pack.json> <symbole.svg> --name \"Nom\" --entity <6 chiffres> [--set 10]");
    const set = String(opt.set || "10");
    if (!/^\d{2}$/.test(set)) throw new Error("--set doit faire 2 chiffres (10 = unité terrestre).");
    const identities = String(opt.identities || "F,H,N,U").toUpperCase().split(",").map((x) => x.trim());
    if (identities.some((x) => !IDENT[x])) throw new Error("--identities : valeurs possibles F,H,N,U");
    const echelons = !opt.echelons || opt.echelons === "all" ? ALL_ECH : String(opt.echelons).split(",").map((x) => x.trim().padStart(2, "0"));
    if (echelons.some((x) => !ECH[x])) throw new Error("--echelons : codes 00,11-18,21-24 ou all");
    const svg = fs.readFileSync(svgFile, "utf8");
    const slug = slugify(opt.slug || opt.name);
    const t = { slug, name: String(opt.name), entity: String(opt.entity), set, identities, echelons,
      direct: !!opt.direct, sourceFile: path.basename(svgFile), sourceSvg: b64(svg) };
    const types = pack.symbolPack.types.filter((x) => x.slug !== slug);
    const replaced = types.length !== pack.symbolPack.types.length;
    pack.symbolPack.types = [...types, t];
    await rebuildAll(pack);
    savePack(file, pack);
    console.log(`${replaced ? "Remplacé" : "Ajouté"} : ${t.name} (${slug}) — ${t._symbols?.length ?? ""} variantes, stats ${JSON.stringify(t.stats)}`);
  } else if (cmd === "remove") {
    const n = pack.symbolPack.types.length;
    pack.symbolPack.types = pack.symbolPack.types.filter((x) => x.slug !== pos[1]);
    if (pack.symbolPack.types.length === n) throw new Error(`Type « ${pos[1]} » absent du pack.`);
    await rebuildAll(pack); savePack(file, pack); console.log(`Retiré : ${pos[1]}`);
  } else if (cmd === "rebuild") {
    await rebuildAll(pack); savePack(file, pack); console.log(`Régénéré : ${pack.symbolPack.types.length} types.`);
  } else if (cmd === "list") {
    const kb = Math.round(fs.statSync(file).size / 1024);
    console.log(`${pack.name} — ${pack.settings.customSymbols.length} symboles, ${kb} Ko`);
    for (const t of pack.symbolPack.types)
      console.log(`  ${t.slug.padEnd(24)} ${t.name.padEnd(28)} entité ${t.set}/${t.entity}  identités ${t.identities.join("")}  échelons ${t.echelons.length}  source ${t.sourceFile}`);
  } else if (cmd === "sheet") {
    await sheet(pack, pos[1] || file.replace(/\.json$/i, ".png")); console.log("Planche écrite.");
  } else throw new Error(`Commande inconnue : ${cmd}`);
})().catch((e) => { console.error("Erreur : " + e.message); process.exit(1); });
