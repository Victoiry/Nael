/* 🌊 Sillage — interface web locale, sans framework */

"use strict";

const ICONES = {
  accueil: '<path d="M3 11.5 12 4l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  paquets: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 3h10M7 9h10M7 13h6"/>',
  stats: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  play: '<path d="m8 5 11 7-11 7z"/>',
  reglages: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1-2.8 2.8-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.6v.2h-4V21a1.7 1.7 0 0 0-1-1.6 1.7 1.7 0 0 0-1.9.3l-.1.1L4.2 17l.1-.1a1.7 1.7 0 0 0 .3-1.9A1.7 1.7 0 0 0 3 14H2.8v-4H3a1.7 1.7 0 0 0 1.6-1 1.7 1.7 0 0 0-.3-1.9L4.2 7 7 4.2l.1.1a1.7 1.7 0 0 0 1.9.3A1.7 1.7 0 0 0 10 3v-.2h4V3a1.7 1.7 0 0 0 1 1.6 1.7 1.7 0 0 0 1.9-.3l.1-.1L19.8 7l-.1.1a1.7 1.7 0 0 0-.3 1.9 1.7 1.7 0 0 0 1.6 1h.2v4H21a1.7 1.7 0 0 0-1.6 1Z"/>',
  horloge: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  flamme: '<path d="M12 22c4 0 7-3 7-7 0-5-4-7-5-12-3 2-4 5-3 8-2-1-3-3-3-5-2 2-3 5-3 8 0 5 3 8 7 8Z"/>',
  cible: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  cartes: '<rect x="7" y="4" width="13" height="17" rx="2"/><path d="M4 8v11a2 2 0 0 0 2 2h11"/>',
  modifier: '<path d="M4 20h4l11-11-4-4L4 16zM13 7l4 4"/>',
  poubelle: '<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6M14 11v6"/>',
  fermer: '<path d="m6 6 12 12M18 6 6 18"/>',
  retour: '<path d="m15 18-6-6 6-6"/>',
  telecharger: '<path d="M12 3v12m-4-4 4 4 4-4M4 19h16"/>',
  envoyer: '<path d="M12 16V4m-4 4 4-4 4 4M4 19h16"/>',
  lune: '<path d="M20 15a8 8 0 0 1-11-11 9 9 0 1 0 11 11Z"/>',
  soleil: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  verifier: '<path d="m5 12 4 4L19 6"/>',
  dossier: '<path d="M3 7a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  eclair: '<path d="m13 2-9 12h7l-1 8 9-12h-7z"/>',
  livre: '<path d="M4 5a3 3 0 0 1 3-3h6v19H7a3 3 0 0 0-3 3zM20 5a3 3 0 0 0-3-3h-6v19h6a3 3 0 0 1 3 3z"/>',
};

const NOTES = [
  { note: 0, libelle: "À revoir", classe: "echec" },
  { note: 1, libelle: "Difficile", classe: "difficile" },
  { note: 2, libelle: "Bien", classe: "bien" },
  { note: 3, libelle: "Facile", classe: "facile" },
];

const ICONES_PAQUETS = ["📚", "🌍", "🐍", "💬", "🧠", "🎨", "🎵", "⚖️", "🧪", "💼", "✈️", "🌱"];

const etat = {
  donnees: null,
  vue: "aujourdhui",
  paquetId: null,
  detail: null,
  session: null,
  chargement: true,
  erreur: null,
  confirmation: null,
};

const app = document.getElementById("app");
const modale = document.getElementById("modale");
const toastElement = document.getElementById("toast");
let toastMinuteur = null;

function icone(nom, taille = 20) {
  return `<svg class="icone" style="width:${taille}px;height:${taille}px" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONES[nom] || ICONES.cartes}</svg>`;
}

function echapper(valeur) {
  return String(valeur ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[c]);
}

function multiligne(valeur) {
  return echapper(valeur).replace(/\n/g, "<br>");
}

function couleurSure(valeur) {
  return /^#[0-9a-fA-F]{6}$/.test(valeur || "") ? valeur : "#e76f51";
}

function toast(message, type = "succes") {
  clearTimeout(toastMinuteur);
  toastElement.textContent = message;
  toastElement.className = `toast${type === "erreur" ? " erreur" : ""}`;
  toastElement.hidden = false;
  toastMinuteur = setTimeout(() => { toastElement.hidden = true; }, 3800);
}

async function api(chemin, options = {}) {
  const configuration = { ...options, headers: { ...(options.headers || {}) } };
  if (configuration.body && typeof configuration.body === "object") {
    configuration.body = JSON.stringify(configuration.body);
    configuration.headers["Content-Type"] = "application/json";
  }
  const reponse = await fetch(chemin, configuration);
  const type = reponse.headers.get("Content-Type") || "";
  const donnees = type.includes("application/json")
    ? await reponse.json()
    : await reponse.text();
  if (!reponse.ok) {
    throw new Error(donnees?.erreur || `Erreur ${reponse.status}`);
  }
  return donnees;
}

function appliquerTheme() {
  const preference = etat.donnees?.parametres?.theme || "auto";
  const sombre = preference === "sombre"
    || (preference === "auto" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = sombre ? "sombre" : "clair";
  document.documentElement.classList.toggle(
    "sans-animations",
    etat.donnees?.parametres?.animations === false
  );
  document.querySelector('meta[name="theme-color"]')?.setAttribute(
    "content", sombre ? "#101714" : "#17352d"
  );
}

async function rafraichir() {
  etat.donnees = await api("/api/etat");
  appliquerTheme();
}

async function initialiser() {
  try {
    await rafraichir();
  } catch (erreur) {
    etat.erreur = erreur.message;
  }
  etat.chargement = false;
  rendre();
}

function paquetsActifs() {
  return (etat.donnees?.paquets || []).filter((p) => !p.archive);
}

function nombreCartesSession() {
  const stats = etat.donnees?.statistiques;
  if (!stats) return 0;
  return stats.session_disponible ?? (stats.dues + stats.nouvelles);
}

function formatDuree(ms) {
  const secondes = Math.round(ms / 1000);
  if (secondes < 60) return `${secondes} s`;
  const minutes = Math.floor(secondes / 60);
  return `${minutes} min ${String(secondes % 60).padStart(2, "0")}`;
}

function delaiCarte(carte) {
  if (carte.total_revisions === 0) return { texte: "Nouvelle", classe: "nouvelle" };
  const delta = new Date(carte.echeance).getTime() - Date.now();
  if (delta <= 0) return { texte: "À réviser", classe: "due" };
  const heures = Math.round(delta / 3600000);
  if (heures < 24) return { texte: `dans ${Math.max(1, heures)} h`, classe: "" };
  const jours = Math.round(delta / 86400000);
  if (jours < 30) return { texte: `dans ${jours} j`, classe: "" };
  return { texte: `dans ${Math.round(jours / 30)} mois`, classe: "" };
}

function graphique(jours, classe = "") {
  const maximum = Math.max(1, ...jours.map((j) => j.compte));
  return `<div class="graphique">${jours.map((jour) => `
    <div class="barre-jour" title="${jour.compte} révision(s)">
      <strong>${jour.compte || ""}</strong>
      <div class="barre-piste">
        <div class="barre-remplissage ${classe}" style="height:${Math.max(3, Math.round(jour.compte / maximum * 100))}%"></div>
      </div>
      <span>${echapper(jour.libelle)}</span>
    </div>`).join("")}</div>`;
}

function barreLaterale() {
  const stats = etat.donnees.statistiques;
  const session = nombreCartesSession();
  const nav = [
    ["aujourdhui", "accueil", "Aujourd'hui"],
    ["paquets", "paquets", "Mes paquets"],
    ["stats", "stats", "Statistiques"],
  ];
  return `<aside class="barre">
    <div class="marque"><img src="/icone.svg" alt="">Sillage</div>
    <button class="bouton-reviser" data-action="demarrer-session">
      ${icone("play")} Réviser <span class="pastille-nombre">${session}</span>
    </button>
    <nav class="navigation" aria-label="Navigation principale">
      ${nav.map(([vue, ic, libelle]) => `
        <button class="nav-bouton ${etat.vue === vue ? "actif" : ""}" data-action="naviguer" data-vue="${vue}">
          ${icone(ic)}<span>${libelle}</span>
        </button>`).join("")}
    </nav>
    <div class="barre-pied">
      <div class="local-badge">${icone("verifier", 15)} 100 % local · hors ligne</div>
      <button class="nav-bouton" data-action="reglages">${icone("reglages")}<span>Réglages</span></button>
    </div>
  </aside>`;
}

function vueAujourdhui() {
  const { statistiques: s, paquets } = etat.donnees;
  const actifs = paquets.filter((p) => !p.archive);
  if (actifs.length === 0) {
    return `<section class="etat-vide">
      <div class="gros-icone">🌊</div>
      <h1>Bienvenue dans votre Sillage</h1>
      <p>Créez un paquet de cartes ou explorez la démonstration. Sillage calculera le meilleur moment pour les réviser.</p>
      <div class="actions" style="justify-content:center">
        <button class="bouton accent" data-action="nouveau-paquet">${icone("plus")} Créer un paquet</button>
        <button class="bouton" data-action="demo">${icone("eclair")} Explorer la démo</button>
      </div>
    </section>`;
  }

  const session = nombreCartesSession();
  const heure = new Date().getHours();
  const salutation = heure < 18 ? "Bonjour" : "Bonsoir";
  const angle = Math.round(s.progression * 360);
  return `
    <header class="entete-page">
      <div><p>${echapper(s.date_fr)}</p><h1>${salutation} 👋</h1></div>
      <button class="bouton" data-action="nouveau-paquet">${icone("plus")} Nouveau paquet</button>
    </header>
    <section class="hero">
      <div>
        <span class="surtitre">Votre session du jour</span>
        <h2>${session > 0 ? `${session} carte${session > 1 ? "s" : ""} pour avancer aujourd'hui` : "Votre esprit est à jour."}</h2>
        <p>${session > 0
          ? `${s.dues} carte${s.dues > 1 ? "s" : ""} à réviser et ${s.nouvelles} nouvelle${s.nouvelles > 1 ? "s" : ""}. Quelques minutes suffisent.`
          : "Aucune carte n'est due pour le moment. Profitez-en, ou ajoutez de nouvelles cartes."}</p>
        <button class="bouton accent" data-action="demarrer-session" ${session === 0 ? "disabled" : ""}>
          ${icone("play")} ${session > 0 ? "Commencer la session" : "Rien à réviser"}
        </button>
      </div>
      <div class="anneau" style="--angle:${angle}deg">
        <div class="anneau-contenu">
          <strong>${s.revues_aujourdhui}/${s.objectif}</strong>
          <span>objectif du jour</span>
        </div>
      </div>
    </section>
    <section class="grille-stats">
      ${[
        ["À réviser", s.dues, "cartes dues", "horloge"],
        ["Nouvelles", s.nouvelles, "prêtes à découvrir", "cartes"],
        ["Série", s.serie, `jour${s.serie > 1 ? "s" : ""} d'affilée`, "flamme"],
        ["Rétention", `${s.retention_30} %`, "sur 30 jours", "cible"],
      ].map(([libelle, valeur, detail, ic]) => `
        <article class="carte carte-stat">
          <div class="ligne-stat"><span>${libelle}</span><span class="icone-stat">${icone(ic, 18)}</span></div>
          <strong>${valeur}</strong><small>${detail}</small>
        </article>`).join("")}
    </section>
    <section class="grille-deux">
      <article class="carte">
        <div class="carte-titre"><h3>Activité de la semaine</h3><span class="discret petit">${s.revues_aujourdhui} aujourd'hui</span></div>
        ${graphique(s.activite_7_jours)}
      </article>
      <article class="carte">
        <div class="carte-titre"><h3>Prochaines échéances</h3><span class="discret petit">7 jours</span></div>
        ${graphique(s.echeances_7_jours, "secondaire")}
      </article>
    </section>
    <section class="section-bas">
      <div class="carte-titre"><h2>Vos paquets</h2><button class="bouton petit-bouton" data-action="naviguer" data-vue="paquets">Tout voir</button></div>
      <div class="liste-paquets">
        ${actifs.map((p) => `
          <article class="ligne-paquet">
            <div class="icone-paquet" style="--couleur-paquet:${couleurSure(p.couleur)}">${echapper(p.icone)}</div>
            <div><h3>${echapper(p.nom)}</h3><p>${p.compteurs.total} carte${p.compteurs.total > 1 ? "s" : ""} · ${p.compteurs.nouvelles} nouvelle${p.compteurs.nouvelles > 1 ? "s" : ""}</p></div>
            <div class="chiffre"><strong>${p.compteurs.dues}</strong><span>à réviser</span></div>
            <button class="bouton petit-bouton" data-action="ouvrir-paquet" data-id="${p.id}">Ouvrir</button>
          </article>`).join("")}
      </div>
    </section>`;
}

function cartePaquet(p) {
  return `<article class="carte carte-paquet" style="--couleur-paquet:${couleurSure(p.couleur)}">
    <div class="haut-paquet">
      <div class="icone-paquet">${echapper(p.icone)}</div>
      <div class="menu-petit">
        <button class="bouton-icone" title="Modifier" data-action="editer-paquet" data-id="${p.id}">${icone("modifier", 17)}</button>
        <button class="bouton-icone" title="Supprimer" data-action="supprimer-paquet" data-id="${p.id}">${icone("poubelle", 17)}</button>
      </div>
    </div>
    <h3>${echapper(p.nom)}</h3>
    <p>${echapper(p.description || "Aucune description.")}</p>
    <div class="compteurs-paquet">
      <span><strong>${p.compteurs.total}</strong> cartes</span>
      <span><strong>${p.compteurs.dues}</strong> dues</span>
      <span><strong>${p.compteurs.nouvelles}</strong> nouvelles</span>
    </div>
    <div class="actions">
      <button class="bouton accent petit-bouton" data-action="demarrer-session" data-id="${p.id}">${icone("play", 16)} Réviser</button>
      <button class="bouton petit-bouton" data-action="ouvrir-paquet" data-id="${p.id}">Ouvrir</button>
    </div>
  </article>`;
}

function vuePaquets() {
  const actifs = paquetsActifs();
  return `<header class="entete-page">
      <div><h1>Mes paquets</h1><p>${actifs.length} paquet${actifs.length > 1 ? "s" : ""} · organisez vos apprentissages</p></div>
      <button class="bouton accent" data-action="nouveau-paquet">${icone("plus")} Nouveau paquet</button>
    </header>
    ${actifs.length ? `<section class="grille-paquets">${actifs.map(cartePaquet).join("")}</section>`
      : `<section class="carte etat-vide"><div class="gros-icone">🗂️</div><h2>Aucun paquet</h2><p>Créez votre premier paquet pour commencer.</p><button class="bouton accent" data-action="nouveau-paquet">Créer un paquet</button></section>`}`;
}

function vueDetailPaquet() {
  const detail = etat.detail;
  if (!detail || detail.paquet.id !== etat.paquetId) {
    return `<p class="discret">Chargement du paquet…</p>`;
  }
  const { paquet, cartes } = detail;
  const stats = etat.donnees.statistiques.paquets.find((p) => p.id === paquet.id) || {};
  return `<header class="entete-page">
      <div>
        <button class="bouton petit-bouton" data-action="naviguer" data-vue="paquets">${icone("retour", 16)} Mes paquets</button>
        <h1 style="margin-top:14px">${echapper(paquet.icone)} ${echapper(paquet.nom)}</h1>
        <p>${echapper(paquet.description || "Aucune description.")}</p>
      </div>
      <div class="actions">
        <button class="bouton" data-action="nouvelle-carte" data-id="${paquet.id}">${icone("plus")} Ajouter une carte</button>
        <button class="bouton accent" data-action="demarrer-session" data-id="${paquet.id}">${icone("play")} Réviser</button>
      </div>
    </header>
    <section class="grille-stats">
      ${[
        ["Cartes", stats.total || 0],
        ["À réviser", stats.dues || 0],
        ["Apprises", stats.apprises || 0],
        ["Rétention", `${stats.retention || 0} %`],
      ].map(([libelle, valeur]) => `<article class="carte carte-stat"><div class="ligne-stat"><span>${libelle}</span></div><strong>${valeur}</strong></article>`).join("")}
    </section>
    <section class="carte tableau-conteneur">
      ${cartes.length ? `<table>
        <thead><tr><th>Recto</th><th>Verso</th><th>État</th><th>Tags</th><th></th></tr></thead>
        <tbody>${cartes.map((carte) => {
          const etatCarte = delaiCarte(carte);
          return `<tr>
            <td><div class="texte-carte">${multiligne(carte.recto)}</div></td>
            <td><div class="texte-carte discret">${multiligne(carte.verso)}</div></td>
            <td><span class="badge ${etatCarte.classe}">${etatCarte.texte}</span></td>
            <td>${carte.tags.map((t) => `<span class="badge">${echapper(t)}</span>`).join(" ")}</td>
            <td><div class="actions">
              <button class="bouton-icone" title="Modifier" data-action="editer-carte" data-id="${carte.id}">${icone("modifier", 16)}</button>
              <button class="bouton-icone" title="Supprimer" data-action="supprimer-carte" data-id="${carte.id}">${icone("poubelle", 16)}</button>
            </div></td>
          </tr>`;
        }).join("")}</tbody>
      </table>` : `<div class="etat-vide"><div class="gros-icone">🃏</div><h2>Ce paquet est vide</h2><p>Ajoutez votre première carte pour lancer les révisions.</p><button class="bouton accent" data-action="nouvelle-carte" data-id="${paquet.id}">Ajouter une carte</button></div>`}
    </section>`;
}

function vueStatistiques() {
  const s = etat.donnees.statistiques;
  if (s.total_cartes === 0) {
    return `<header class="entete-page"><div><h1>Statistiques</h1><p>Votre progression apparaîtra ici.</p></div></header>
      <section class="carte etat-vide"><div class="gros-icone">📈</div><h2>Pas encore de données</h2><p>Ajoutez des cartes et terminez une session pour voir vos statistiques.</p></section>`;
  }
  return `<header class="entete-page"><div><h1>Votre progression</h1><p>${s.total_cartes} cartes · ${s.apprises} apprises · ${s.matures} matures</p></div></header>
    <section class="grille-stats">
      ${[
        ["Rétention", `${s.retention_30} %`, "sur les 30 derniers jours", "cible"],
        ["Série", `${s.serie} j`, "jours consécutifs", "flamme"],
        ["Aujourd'hui", s.revues_aujourdhui, `${s.reussies_aujourdhui} réussies`, "verifier"],
        ["Temps", formatDuree(s.temps_aujourdhui_ms), "de révision aujourd'hui", "horloge"],
      ].map(([libelle, valeur, detail, ic]) => `<article class="carte carte-stat"><div class="ligne-stat"><span>${libelle}</span><span class="icone-stat">${icone(ic, 18)}</span></div><strong>${valeur}</strong><small>${detail}</small></article>`).join("")}
    </section>
    <section class="grille-deux">
      <article class="carte"><div class="carte-titre"><h3>Révisions · 7 jours</h3></div>${graphique(s.activite_7_jours)}</article>
      <article class="carte"><div class="carte-titre"><h3>Charge à venir</h3></div>${graphique(s.echeances_7_jours, "secondaire")}</article>
    </section>
    <section class="carte tableau-conteneur">
      <div class="carte-titre"><h3>Par paquet</h3></div>
      <table><thead><tr><th>Paquet</th><th>Cartes</th><th>Apprises</th><th>Matures</th><th>Rétention</th></tr></thead>
      <tbody>${s.paquets.map((p) => `<tr>
        <td>${echapper(p.icone)} <strong>${echapper(p.nom)}</strong></td>
        <td>${p.total}</td><td>${p.apprises}</td><td>${p.matures}</td><td>${p.retention} %</td>
      </tr>`).join("")}</tbody></table>
    </section>`;
}

function vueSession() {
  const session = etat.session;
  if (!session) return "";
  if (session.termine) {
    const total = session.reponses.length;
    const reussies = session.reponses.filter((r) => r.note >= 2).length;
    const erreurs = session.reponses.filter((r) => r.note === 0).length;
    return `<div class="session"><div class="session-corps"><section class="resume-session">
      <div class="trophee">🌟</div>
      <h1>Session terminée</h1>
      <p class="discret">Chaque révision laisse une trace. À demain pour la suite.</p>
      <div class="resume-chiffres">
        <div class="carte"><strong>${total}</strong><span>réponses</span></div>
        <div class="carte"><strong>${total ? Math.round(reussies / total * 100) : 0} %</strong><span>réussite</span></div>
        <div class="carte"><strong>${formatDuree(Date.now() - session.debut)}</strong><span>durée</span></div>
      </div>
      <div class="actions" style="justify-content:center">
        <button class="bouton" data-action="quitter-session">Retour au tableau de bord</button>
        ${erreurs ? `<button class="bouton accent" data-action="reviser-erreurs">Revoir les ${erreurs} carte${erreurs > 1 ? "s" : " ratée" + (erreurs > 1 ? "s" : "")}</button>` : ""}
      </div>
    </section></div></div>`;
  }

  const carte = session.cartes[session.index];
  const previsualisation = session.previs[carte.id] || {};
  const progression = session.cartes.length ? session.index / session.cartes.length * 100 : 0;
  const paquet = etat.donnees.paquets.find((p) => p.id === carte.paquet_id);
  return `<div class="session">
    <header class="session-entete">
      <button class="bouton petit-bouton" data-action="quitter-session">${icone("fermer", 16)} Terminer</button>
      <div class="progression-piste"><div class="progression-remplissage" style="width:${progression}%"></div></div>
      <div class="progression-texte">${session.index + 1} / ${session.cartes.length}</div>
    </header>
    <div class="session-corps"><div class="session-contenu">
      <div class="carte-revision">
        <span class="badge">${echapper(paquet?.icone || "📚")} ${echapper(paquet?.nom || "Révision")}</span>
        <div class="question" style="margin-top:24px">${multiligne(carte.recto)}</div>
        ${session.montree ? `
          <div class="reponse">${multiligne(carte.verso)}</div>
          ${carte.astuce && etat.donnees.parametres.afficher_astuces ? `<div class="astuce">💡 ${multiligne(carte.astuce)}</div>` : ""}
        ` : `<button class="bouton primaire" data-action="afficher-reponse">Afficher la réponse &nbsp;<kbd>Espace</kbd></button>`}
      </div>
      ${session.montree ? `<div class="notes">${NOTES.map((n, index) => `
        <button class="note-bouton ${n.classe}" data-action="noter" data-note="${n.note}">
          <strong>${n.libelle}</strong>
          <span>${echapper(previsualisation[n.note] || "")}</span>
          <kbd>${index + 1}</kbd>
        </button>`).join("")}</div>` : ""}
    </div></div>
  </div>`;
}

function rendre() {
  if (etat.chargement) return;
  if (etat.erreur) {
    app.innerHTML = `<section class="etat-vide"><div class="gros-icone">⚠️</div><h1>Sillage ne répond pas</h1><p>${echapper(etat.erreur)}</p><button class="bouton accent" data-action="reessayer">Réessayer</button></section>`;
    return;
  }
  let contenu = "";
  if (etat.vue === "paquets") contenu = vuePaquets();
  else if (etat.vue === "paquet") contenu = vueDetailPaquet();
  else if (etat.vue === "stats") contenu = vueStatistiques();
  else contenu = vueAujourdhui();
  app.innerHTML = `<div class="coque">${barreLaterale()}<main class="contenu"><div class="contenu-interieur">${contenu}</div></main></div>${vueSession()}`;
}

/* -- modales et formulaires ---------------------------------------------- */

function ouvrirModale(titre, corps) {
  if (modale.open) modale.close();
  modale.innerHTML = `<div class="modale-entete"><h2>${titre}</h2><button class="bouton-icone" data-action="fermer-modale" aria-label="Fermer">${icone("fermer")}</button></div><div class="modale-corps">${corps}</div>`;
  modale.showModal();
}

function fermerModale() {
  if (modale.open) modale.close();
}

function formulairePaquet(paquet = null) {
  ouvrirModale(paquet ? "Modifier le paquet" : "Nouveau paquet", `
    <form data-form="paquet">
      <input type="hidden" name="id" value="${echapper(paquet?.id || "")}">
      <div class="champ"><label for="nom-paquet">Nom du paquet</label><input id="nom-paquet" name="nom" required maxlength="80" value="${echapper(paquet?.nom || "")}" placeholder="Ex. Histoire de l'art"></div>
      <div class="champ"><label for="description-paquet">Description</label><textarea id="description-paquet" name="description" maxlength="400" placeholder="Ce que vous allez apprendre…">${echapper(paquet?.description || "")}</textarea></div>
      <div class="grille-champs">
        <div class="champ"><label for="icone-paquet">Icône</label><select id="icone-paquet" name="icone">${ICONES_PAQUETS.map((i) => `<option value="${i}" ${paquet?.icone === i ? "selected" : ""}>${i}</option>`).join("")}</select></div>
        <div class="champ"><label for="couleur-paquet">Couleur</label><input id="couleur-paquet" type="color" name="couleur" value="${couleurSure(paquet?.couleur)}"></div>
      </div>
      <div class="modale-pied"><button type="button" class="bouton" data-action="fermer-modale">Annuler</button><button type="submit" class="bouton accent">${paquet ? "Enregistrer" : "Créer le paquet"}</button></div>
    </form>`);
}

function formulaireCarte(paquetId, carte = null) {
  ouvrirModale(carte ? "Modifier la carte" : "Nouvelle carte", `
    <form data-form="carte">
      <input type="hidden" name="id" value="${echapper(carte?.id || "")}">
      <input type="hidden" name="paquet_id" value="${echapper(paquetId)}">
      <div class="champ"><label for="recto">Recto — question</label><textarea id="recto" name="recto" required maxlength="3000" placeholder="Que voulez-vous retenir ?">${echapper(carte?.recto || "")}</textarea></div>
      <div class="champ"><label for="verso">Verso — réponse</label><textarea id="verso" name="verso" required maxlength="5000" placeholder="La réponse, avec vos mots…">${echapper(carte?.verso || "")}</textarea></div>
      <div class="champ"><label for="astuce">Astuce (facultatif)</label><input id="astuce" name="astuce" maxlength="1000" value="${echapper(carte?.astuce || "")}" placeholder="Un moyen mnémotechnique…"></div>
      <div class="champ"><label for="tags">Tags (séparés par des virgules)</label><input id="tags" name="tags" value="${echapper(carte?.tags?.join(", ") || "")}" placeholder="vocabulaire, chapitre 1"></div>
      <div class="modale-pied"><button type="button" class="bouton" data-action="fermer-modale">Annuler</button><button type="submit" class="bouton accent">${carte ? "Enregistrer" : "Ajouter la carte"}</button></div>
    </form>`);
}

function formulaireReglages() {
  const p = etat.donnees.parametres;
  ouvrirModale("Réglages", `
    <form data-form="parametres">
      <h3>Apprentissage</h3>
      <div class="grille-champs">
        <div class="champ"><label for="nouvelles">Nouvelles cartes / jour</label><input id="nouvelles" type="number" min="0" max="500" name="nouvelles_par_jour" value="${p.nouvelles_par_jour}"></div>
        <div class="champ"><label for="revisions">Révisions max / jour</label><input id="revisions" type="number" min="1" max="2000" name="revisions_par_jour" value="${p.revisions_par_jour}"></div>
      </div>
      <div class="champ"><label for="objectif">Objectif quotidien (réponses)</label><input id="objectif" type="number" min="1" max="1000" name="objectif_quotidien" value="${p.objectif_quotidien}"></div>
      <h3 style="margin-top:26px">Apparence</h3>
      <div class="champ"><label for="theme">Thème</label><select id="theme" name="theme"><option value="auto" ${p.theme === "auto" ? "selected" : ""}>Automatique</option><option value="clair" ${p.theme === "clair" ? "selected" : ""}>Clair</option><option value="sombre" ${p.theme === "sombre" ? "selected" : ""}>Sombre</option></select></div>
      <div class="champ interrupteur"><input id="animations" type="checkbox" name="animations" ${p.animations ? "checked" : ""}><label for="animations">Animations de l'interface</label></div>
      <div class="champ interrupteur"><input id="astuces" type="checkbox" name="afficher_astuces" ${p.afficher_astuces ? "checked" : ""}><label for="astuces">Afficher les astuces pendant les révisions</label></div>
      <div class="modale-pied"><button type="button" class="bouton" data-action="fermer-modale">Annuler</button><button type="submit" class="bouton accent">Enregistrer</button></div>
    </form>
    <hr style="border:0;border-top:1px solid var(--bordure);margin:24px 0">
    <h3>Vos données</h3>
    <p class="discret petit">Tout est stocké dans un fichier JSON sur cet appareil.</p>
    <div class="actions">
      <a class="bouton petit-bouton" href="/api/export" download>${icone("telecharger", 16)} Exporter JSON</a>
      <a class="bouton petit-bouton" href="/api/export.csv" download>${icone("telecharger", 16)} Exporter CSV</a>
      <button class="bouton petit-bouton" data-action="choisir-import">${icone("envoyer", 16)} Importer JSON</button>
      <input id="fichier-import" type="file" accept="application/json,.json" hidden>
      <button class="bouton petit-bouton danger" data-action="reinitialiser">${icone("poubelle", 16)} Tout effacer</button>
    </div>`);
}

function demanderConfirmation(titre, message, action) {
  etat.confirmation = action;
  ouvrirModale(titre, `<p>${message}</p><div class="modale-pied"><button class="bouton" data-action="fermer-modale">Annuler</button><button class="bouton accent" data-action="confirmer">Confirmer</button></div>`);
}

/* -- sessions ------------------------------------------------------------- */

async function demarrerSession(paquetId = null) {
  try {
    const suffixe = paquetId ? `?paquet_id=${encodeURIComponent(paquetId)}` : "";
    const donnees = await api(`/api/session${suffixe}`);
    if (!donnees.cartes.length) {
      toast("Aucune carte à réviser pour le moment.");
      return;
    }
    etat.session = {
      cartes: donnees.cartes,
      previs: donnees.previsualisations,
      index: 0,
      montree: false,
      reponses: [],
      debut: Date.now(),
      termine: false,
      envoi: false,
    };
    rendre();
  } catch (erreur) {
    toast(erreur.message, "erreur");
  }
}

async function noter(note) {
  const session = etat.session;
  if (!session || session.termine || !session.montree || session.envoi) return;
  session.envoi = true;
  try {
    const carte = session.cartes[session.index];
    const resultat = await api("/api/revisions", {
      method: "POST",
      body: {
        carte_id: carte.id,
        note,
        duree_ms: Math.min(300000, Date.now() - session.debut),
      },
    });
    session.reponses.push({ carte_id: carte.id, note, carte: resultat.carte });
    session.previs[carte.id] = resultat.previsualisation;
    if (note === 0) session.cartes.push(resultat.carte);
    session.index += 1;
    session.montree = false;
    if (session.index >= session.cartes.length) {
      session.termine = true;
      await rafraichir();
    }
    rendre();
  } catch (erreur) {
    toast(erreur.message, "erreur");
  } finally {
    session.envoi = false;
  }
}

function quitterSession() {
  etat.session = null;
  rafraichir().then(rendre).catch((erreur) => toast(erreur.message, "erreur"));
}

function reviserErreurs() {
  const ancienne = etat.session;
  const vues = new Set();
  const cartes = [];
  for (const reponse of ancienne.reponses) {
    if (reponse.note === 0 && !vues.has(reponse.carte_id)) {
      vues.add(reponse.carte_id);
      cartes.push(reponse.carte);
    }
  }
  if (!cartes.length) return;
  etat.session = {
    cartes,
    previs: ancienne.previs,
    index: 0,
    montree: false,
    reponses: [],
    debut: Date.now(),
    termine: false,
    envoi: false,
  };
  rendre();
}

/* -- événements ----------------------------------------------------------- */

document.addEventListener("click", async (evenement) => {
  const cible = evenement.target.closest("[data-action]");
  if (!cible) return;
  const action = cible.dataset.action;
  const id = cible.dataset.id;
  try {
    if (action === "naviguer") {
      etat.vue = cible.dataset.vue;
      rendre();
    } else if (action === "reessayer") {
      etat.chargement = true;
      etat.erreur = null;
      rendre();
      await initialiser();
    } else if (action === "ouvrir-paquet") {
      etat.detail = await api(`/api/paquets/${encodeURIComponent(id)}`);
      etat.paquetId = id;
      etat.vue = "paquet";
      rendre();
    } else if (action === "demarrer-session") {
      await demarrerSession(id || null);
    } else if (action === "nouveau-paquet") {
      formulairePaquet();
    } else if (action === "editer-paquet") {
      const paquet = etat.donnees.paquets.find((p) => p.id === id);
      if (paquet) formulairePaquet(paquet);
    } else if (action === "supprimer-paquet") {
      const paquet = etat.donnees.paquets.find((p) => p.id === id);
      demanderConfirmation(
        "Supprimer ce paquet ?",
        `Le paquet <strong>${echapper(paquet?.nom || "")}</strong>, ses cartes et son historique seront définitivement supprimés.`,
        async () => {
          await api(`/api/paquets/${encodeURIComponent(id)}`, { method: "DELETE" });
          fermerModale();
          if (etat.vue === "paquet") etat.vue = "paquets";
          await rafraichir();
          rendre();
          toast("Paquet supprimé.");
        }
      );
    } else if (action === "nouvelle-carte") {
      formulaireCarte(id);
    } else if (action === "editer-carte") {
      const carte = etat.detail?.cartes.find((c) => c.id === id);
      if (carte) formulaireCarte(carte.paquet_id, carte);
    } else if (action === "supprimer-carte") {
      demanderConfirmation(
        "Supprimer cette carte ?",
        "La carte et son historique de révision seront supprimés.",
        async () => {
          await api(`/api/cartes/${encodeURIComponent(id)}`, { method: "DELETE" });
          fermerModale();
          etat.detail = await api(`/api/paquets/${encodeURIComponent(etat.paquetId)}`);
          await rafraichir();
          rendre();
          toast("Carte supprimée.");
        }
      );
    } else if (action === "demo") {
      await api("/api/demo", { method: "POST", body: {} });
      await rafraichir();
      rendre();
      toast("Bienvenue ! Trois paquets de démonstration ont été ajoutés.");
    } else if (action === "reglages") {
      formulaireReglages();
    } else if (action === "fermer-modale") {
      fermerModale();
    } else if (action === "confirmer") {
      const actionConfirmation = etat.confirmation;
      etat.confirmation = null;
      if (actionConfirmation) await actionConfirmation();
    } else if (action === "afficher-reponse") {
      etat.session.montree = true;
      rendre();
    } else if (action === "noter") {
      await noter(Number(cible.dataset.note));
    } else if (action === "quitter-session") {
      quitterSession();
    } else if (action === "reviser-erreurs") {
      reviserErreurs();
    } else if (action === "choisir-import") {
      document.getElementById("fichier-import")?.click();
    } else if (action === "reinitialiser") {
      demanderConfirmation(
        "Tout effacer ?",
        "<strong>Cette action est irréversible.</strong> Tous les paquets, cartes et historiques seront supprimés.",
        async () => {
          await api("/api/reinitialiser", {
            method: "POST",
            body: { confirmation: "EFFACER" },
          });
          fermerModale();
          etat.vue = "aujourdhui";
          etat.detail = null;
          await rafraichir();
          rendre();
          toast("Les données ont été effacées.");
        }
      );
    }
  } catch (erreur) {
    toast(erreur.message, "erreur");
  }
});

document.addEventListener("submit", async (evenement) => {
  const formulaire = evenement.target.closest("form[data-form]");
  if (!formulaire) return;
  evenement.preventDefault();
  const type = formulaire.dataset.form;
  const donnees = Object.fromEntries(new FormData(formulaire));
  const bouton = formulaire.querySelector('[type="submit"]');
  if (bouton) bouton.disabled = true;
  try {
    if (type === "paquet") {
      if (donnees.id) {
        await api(`/api/paquets/${encodeURIComponent(donnees.id)}`, {
          method: "PATCH", body: donnees,
        });
      } else {
        await api("/api/paquets", { method: "POST", body: donnees });
      }
      toast(donnees.id ? "Paquet mis à jour." : "Paquet créé.");
    } else if (type === "carte") {
      donnees.tags = String(donnees.tags || "").split(",").map((t) => t.trim()).filter(Boolean);
      if (donnees.id) {
        await api(`/api/cartes/${encodeURIComponent(donnees.id)}`, {
          method: "PATCH", body: donnees,
        });
      } else {
        await api("/api/cartes", { method: "POST", body: donnees });
      }
      toast(donnees.id ? "Carte mise à jour." : "Carte ajoutée.");
    } else if (type === "parametres") {
      donnees.nouvelles_par_jour = Number(donnees.nouvelles_par_jour);
      donnees.revisions_par_jour = Number(donnees.revisions_par_jour);
      donnees.objectif_quotidien = Number(donnees.objectif_quotidien);
      donnees.animations = formulaire.elements.animations.checked;
      donnees.afficher_astuces = formulaire.elements.afficher_astuces.checked;
      await api("/api/parametres", { method: "PATCH", body: donnees });
      toast("Réglages enregistrés.");
    }
    fermerModale();
    await rafraichir();
    if (etat.vue === "paquet" && etat.paquetId) {
      etat.detail = await api(`/api/paquets/${encodeURIComponent(etat.paquetId)}`);
    }
    rendre();
  } catch (erreur) {
    toast(erreur.message, "erreur");
  } finally {
    if (bouton) bouton.disabled = false;
  }
});

document.addEventListener("change", async (evenement) => {
  if (evenement.target.id !== "fichier-import") return;
  const fichier = evenement.target.files?.[0];
  if (!fichier) return;
  try {
    const contenu = JSON.parse(await fichier.text());
    demanderConfirmation(
      "Importer ces données ?",
      "L'import remplacera vos paquets et cartes actuels. Pensez à exporter une sauvegarde avant.",
      async () => {
        await api("/api/import", {
          method: "POST",
          body: { donnees: contenu, mode: "remplacer" },
        });
        fermerModale();
        await rafraichir();
        etat.vue = "aujourdhui";
        rendre();
        toast("Données importées avec succès.");
      }
    );
  } catch (erreur) {
    toast("Fichier JSON invalide.", "erreur");
  }
});

document.addEventListener("keydown", (evenement) => {
  if (modale.open) return;
  const balise = document.activeElement?.tagName;
  if (["INPUT", "TEXTAREA", "SELECT"].includes(balise)) return;
  const session = etat.session;
  if (!session || session.termine) return;
  if (!session.montree && (evenement.code === "Space" || evenement.key === "Enter")) {
    evenement.preventDefault();
    session.montree = true;
    rendre();
  } else if (session.montree && ["1", "2", "3", "4"].includes(evenement.key)) {
    evenement.preventDefault();
    noter(Number(evenement.key) - 1);
  } else if (evenement.key === "Escape") {
    quitterSession();
  }
});

modale.addEventListener("click", (evenement) => {
  if (evenement.target === modale) fermerModale();
});

window.matchMedia("(prefers-color-scheme: dark)").addEventListener?.("change", appliquerTheme);

initialiser();