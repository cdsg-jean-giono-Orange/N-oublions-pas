// Version des données = version du script (enfants-carte.js?v=N) : évite le cache de GitHub Pages après une mise à jour.
const versionDonnees = (document.currentScript?.src.match(/[?&]v=([^&]+)/) || [])[1] || '';
const avecVersion = path => versionDonnees ? path + '?v=' + versionDonnees : path;
(async () => {
  const panel = document.getElementById('enfant-list');
  const results = document.getElementById('lieux');
  const search = document.getElementById('enfant-q');
  const firstName = document.getElementById('enfant-prenom');
  const firstNameChoice = document.getElementById('enfant-prenom-choix');
  const dialog = document.getElementById('enfant-fiche');
  // La fiche d’un enfant se ferme aussi en cliquant à côté (sur le fond grisé).
  dialog?.addEventListener('click', event => {
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !dialog?.open && typeof deselectPlace === 'function') deselectPlace();
  });
  const dialogName = document.getElementById('enfant-fiche-nom');
  const dialogContent = document.getElementById('enfant-fiche-contenu');
  const selection = document.getElementById('enfant-selection');
  const year = document.getElementById('enfant-annee');
  const yearLabel = document.getElementById('enfant-annee-texte');
  const convoyDates = new Map();
  const convoyRoutes = new Map();
  const allYears = year.min;
  const criteriaInputs = [...document.querySelectorAll('input[name=enfant-critere]')];
  const total = document.getElementById('enfant-count');
  const status = document.getElementById('plaques-status');
  const mapContainer = document.getElementById('carte-enfants');
  const france = [46.6, 2.4];
  const paris = [48.8566, 2.3522];
  const parisSource = 'https://opendata.paris.fr/explore/dataset/plaques_commemoratives_1939-1945/';
  const colors = { plaque: '#2563eb', rafle: '#b91c1c', ecole: '#d97706', refuge: '#16803d', domicile: '#6b7280' };
  const labels = { plaque: 'Plaque commémorative', rafle: 'Arrestation ou rafle', ecole: 'Établissement', refuge: 'Refuge ou lieu de sauvetage', domicile: 'Dernière adresse connue (commune)' };
  const metadata = {
    izieu: { name: 'Maison d’Izieu', categories: ['rafle', 'ecole', 'refuge'], point: [45.65, 5.63], approximate: true },
    'perigueux-saint-jean': { name: 'École Saint-Jean · Périgueux', categories: ['ecole', 'refuge'], point: [45.184, 0.721], approximate: true },
    'clamart-segaux': { name: 'Institution Ségaux · Clamart', categories: ['ecole', 'refuge'], point: [48.801, 2.266], approximate: true },
    roubaudi: { name: 'Accueil par Pierre Roubaudi', categories: ['ecole', 'refuge'] },
    clerbois: { name: 'Accueil par Marcel et Lucienne Clerbois', categories: ['refuge'] },
    'dieulefit-beauvallon': { name: 'École de Beauvallon · Dieulefit', categories: ['ecole', 'refuge'], point: [44.523, 5.066], approximate: true }
  };
  const markers = new Map();
  let selected = null;
  let scope = 'france';
  let records = [];
  const linkedChildren = new Map();
  let visible = [];
  // Les sauvetages ont leur carte dans l’onglet « Ils ont été sauvés » : la carte des enfants traqués ne les affiche pas.
  let activeCategories = new Set(['rafle', 'ecole', 'plaque', 'domicile']);
  const pageSize = 100;
  let childLimit = pageSize;
  let map = null;
  let layer = null;
  if (typeof L !== 'undefined') {
    map = L.map(mapContainer).setView(france, 6);
    map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');   // sans le drapeau ajouté par défaut
    // Même fond que la page Trains : OpenStreetMap France, noms de lieux en français.
    L.tileLayer('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&STYLE=normal&FORMAT=image/png&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}', {
      attribution: '© <a href="https://www.ign.fr/">IGN</a> – Géoplateforme',
      maxZoom: 19
    }).addTo(map);
    layer = L.layerGroup().addTo(map);

    // Ligne de démarcation (1940-1942), tracé du Département de l’Ain publié sur data.gouv.fr (Licence Ouverte).
    fetch(avecVersion('docs/ligne-demarcation-1940.json')).then(r => r.ok ? r.json() : null).then(ligne => {
      if (!ligne?.points) return;
      map.attributionControl.addAttribution('Ligne de démarcation : <a href="' + ligne.url + '">Département de l’Ain</a>');
      L.polyline(ligne.points, { color: '#7a1f1f', weight: 2.5, dashArray: '8 6', opacity: .85 })
        .bindTooltip('Ligne de démarcation · ' + ligne.periode + ' : zone occupée au nord et à l’ouest, zone dite « libre » au sud', { sticky: true })
        .addTo(map);
    }).catch(() => {});
  } else {
    mapContainer.textContent = 'Carte interactive indisponible. Les fiches et les liens de localisation restent accessibles.';
  }

  function newTabLink(label, url) {
    const link = el('a', label);
    link.href = url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    return link;
  }

  function appendSources(target, sources) {
    if (!sources?.length) return;
    const p = el('p', 'Sources : ');
    sources.forEach((url, i) => {
      if (i) p.append(' · ');
      const host = new URL(url).hostname.replace(/^www\./, '');
      p.append(newTabLink(host, url));
    });
    target.append(p);
  }

  function nameOf(person) {
    return [person.prenom, person.nom].filter(Boolean).join(' ');
  }

  function showLocation(record) {
    if (!map || !record.point) return;
    map.setView(record.point, record.approximate ? 12 : 16);
    markers.get(record.id)?.openPopup();
  }

  function appendLocation(target, record) {
    if (record.point && map) {
      const button = el('button', 'Afficher sur la carte');
      button.type = 'button';
      button.onclick = () => showLocation(record);
      target.append(button, ' ');
    }
    const query = record.address || record.point?.join(',');
    if (query) {
      const url = new URL('https://www.google.com/maps/search/');
      url.searchParams.set('api', '1');
      url.searchParams.set('query', query);
      target.append(newTabLink('Ouvrir dans Google Maps ↗', url));
    }
    if (!record.point && !record.address) target.append(el('p', 'Localisation à vérifier.'));
    else if (record.approximate) target.append(el('p', 'Repère à l’échelle de la commune.'));
  }

  function appendJustes(target, record) {
    if (!record.justes?.length) return;
    const dossier = record.sources?.find(url => url.includes('yadvashem-france.org/dossier/'));
    const p = el('p', 'Justes liés à ce lieu ou à ce dossier : ');
    record.justes.forEach((nom, i) => {
      if (i) p.append(' · ');
      p.append(dossier ? newTabLink(nom + ' ↗', dossier) : nom);
    });
    target.append(p);
  }

  function childId(record, child) {
    const slug = person => norm(nameOf(person)).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    const name = slug(child);
    const homonyms = (record.enfants || []).filter(person => slug(person) === name);
    const index = homonyms.indexOf(child);
    return 'enfant-' + record.id + '-' + name + (index > 0 ? '-fiche-' + (index + 1) : '');
  }

  function childrenAt(record) {
    const direct = (record.enfants || []).map(child => ({ record, child }));
    return direct.concat(linkedChildren.get(record.id) || []);
  }

  function inYear(date) {
    return year.value === allYears || date?.slice(0, 4) === year.value;
  }

  function childInYear(record, child) {
    const departure = convoyDates.get(String(child.convoi ?? ''));
    const arrest = /arrêté|raflé/i.test(child.statut || '') ? record.date : null;
    return inYear(departure) || inYear(arrest);
  }

  function childrenInYear(record) {
    return childrenAt(record).filter(({ record: origin, child }) => childInYear(origin, child));
  }

  // Catégories propres à chaque enfant : un enfant arrêté ou déporté ne compte pas parmi les « sauvetages »
  // même si son lieu en est un (Izieu) ; un enfant accueilli et non arrêté ne compte pas parmi les arrestations.
  function childCategories(origin, child) {
    const text = [child.statut, child.devenir, child.parcours, child.retour].filter(Boolean).join(' ');
    const caught = child.convoi != null || /d[ée]port|arr[êe]t[ée]|raf?l[ée]|intern[ée]|mort dans un camp|tu[ée] en France/i.test(text);
    const cats = new Set(origin.categories || []);
    if (caught) { cats.delete('refuge'); return cats; }
    // enfant caché et non arrêté : il ne relève que des sauvetages, même si son lieu est aussi une école
    if (cats.has('refuge') || /sauv[ée]|cach[ée]/i.test(child.statut || '')) return new Set(['refuge']);
    return cats;
  }

  // Section « Ils ont été sauvés » : enfants non arrêtés d’un lieu de sauvetage, et enfants revenus de déportation.
  // Lieu (commune) d’un enfant sauvé ou revenu : commune du lieu de sauvetage, ou départ du convoi pour un retour.
  function savedTown(record, child, returned) {
    if (returned) {
      const route = convoyRoutes.get(String(child.convoi ?? ''));
      if (route?.depart) return route.depart;
    }
    if (record.commune) return record.commune;
    const lieu = record.lieu || '';
    const cp = lieu.match(/\b\d{5}\s+([^,;()]+)/);
    if (cp) return cp[1].trim();
    const parts = (record.name || '').split(' · ');
    if (parts.length > 1 && !/protégés par/.test(parts[1])) return parts[parts.length - 1].trim();
    const base = (lieu || parts[0]).split(/\s*[(,]|\s+et\s+/)[0].trim();
    if (!base || /^(accueil|refuge|rue|cours|cin[ée]ma|coll[èe]ge|[ée]tablissement|institution|pensionnat|orphelinat|maternit|pr[ée]ventorium|maison)\b/i.test(base)) return 'Lieu à préciser';
    return base;
  }

  function savedCamps(child) {
    const route = convoyRoutes.get(String(child.convoi ?? ''));
    return [...new Set([child.camp, ...(child.camps_documentes || []), ...(route?.destinations || [])].filter(Boolean))];
  }

  // Parcours des enfants sauvés (docs/enfants-parcours.json) : type de refuge et étapes successives.
  let parcoursData = {};
  const PARCOURS_TYPES = {
    famille: 'Famille d’accueil', campagne: 'Ferme, hameau ou village', institution: 'Couvent, pensionnat, école ou hospice',
    reseau: 'Maison d’enfants ou réseau de sauvetage', frontiere: 'Passage en Suisse ou en Espagne', retour: 'Revenus de déportation'
  };
  let parcoursFiltre = '', flechesSeules = false;
  function parcoursOf(record) { return parcoursData.records?.[record.id] || null; }
  function parcoursType(record, child, returned) {
    if (returned) return 'retour';
    const p = parcoursOf(record);
    if (p?.type && PARCOURS_TYPES[p.type]) return p.type;
    const text = [record.name, record.lieu, record.faits, record.description].filter(Boolean).join(' ');
    if (/maison d.enfants|colonie|izieu|OSE\b|r[ée]seau/i.test(text)) return 'reseau';
    if (/couvent|pensionnat|internat|coll[eè]ge|[ée]cole|institution|orphelinat|pr[ée]ventorium|pouponni[eè]re/i.test(text)) return 'institution';
    if (/ferme|village|hameau/i.test(text)) return 'campagne';
    return 'famille';
  }
  function etapesOf(record) { return parcoursOf(record)?.etapes || []; }

  let savedAll = null;
  function renderSaved() {
    const hidden = document.getElementById('sauves-caches');
    const back = document.getElementById('sauves-revenus');
    if (!hidden || !back) return;
    const seen = new Set();
    const saved = [], returned = [];
    for (const record of records) {
      for (const child of record.enfants || []) {
        const key = norm(nameOf(child)) + '|' + (child.naissance || '');
        if (seen.has(key)) continue;
        const entry = { record, child };
        if ((record.categories || []).includes('refuge') && childCategories(record, child).has('refuge')) { saved.push(entry); seen.add(key); }
        else if (child.retour && !/^\s*aucun/i.test(child.retour)) { returned.push(entry); seen.add(key); }
      }
    }
    const byName = (a, b) => [a.child.nom, a.child.prenom].join(' ').localeCompare([b.child.nom, b.child.prenom].join(' '), 'fr');
    saved.sort(byName); returned.sort(byName);
    for (const entry of saved) Object.assign(entry, { ville: savedTown(entry.record, entry.child, false), camps: savedCamps(entry.child), type: parcoursType(entry.record, entry.child, false) });
    for (const entry of returned) Object.assign(entry, { ville: savedTown(entry.record, entry.child, true), camps: savedCamps(entry.child), type: parcoursType(entry.record, entry.child, true) });
    savedAll = { saved, returned };
    const summary = document.getElementById('sauves-bilan');
    summary.textContent = saved.length + ' enfants cachés ou protégés et ' + returned.length + ' enfants revenus de déportation sont documentés dans nos fiches à ce jour.';
    const chiffre = document.getElementById('bandeau-sauves-chiffre');
    if (chiffre) chiffre.textContent = 'Sur ce site : ' + (saved.length + returned.length) + ' de ces enfants ont déjà leur fiche nominative et leur carte. La liste s’allonge au fil des recherches.';
    applySavedFilters();
  }

  function renderParcoursBoutons(parcoursDisponibles, totaux, trajetsDisponibles, totalTrajets) {
    const box = document.getElementById('sauves-parcours');
    if (!box || !savedAll) return;
    box.replaceChildren();
    const titre = el('h3', 'Leurs parcours');
    const aide = el('p', 'Comment ces enfants ont-ils été sauvés ? Cliquez sur un parcours pour afficher les enfants concernés sur la carte et dans la liste. Le classement est fait à partir du récit de chaque dossier ; il reste à vérifier dans les sources.');
    aide.className = 'sauves-parcours-aide';
    const rangee = el('div', '');
    rangee.className = 'sauves-parcours-boutons';
    const bouton = (cle, libelle, n) => {
      const b = el('button', '');
      b.type = 'button';
      b.disabled = n === 0 && cle !== parcoursFiltre && !(cle === '__fleches' && flechesSeules);
      b.append(el('strong', String(n)), el('span', libelle));
      b.setAttribute('aria-pressed', String(parcoursFiltre === cle || (cle === '__fleches' && flechesSeules)));
      b.dataset.parcours = cle;
      b.onclick = () => {
        if (cle === '__fleches') { flechesSeules = !flechesSeules; }
        else { parcoursFiltre = parcoursFiltre === cle ? '' : cle; }
        applySavedFilters(cle);
      };
      return b;
    };
    const reset = el('button', 'Tous les parcours');
    reset.type = 'button';
    reset.setAttribute('aria-pressed', String(!parcoursFiltre && !flechesSeules));
    reset.onclick = () => {
      parcoursFiltre = '';
      flechesSeules = false;
      applySavedFilters('tous');
    };
    reset.dataset.parcours = 'tous';
    rangee.append(reset);
    for (const [cle, libelle] of Object.entries(PARCOURS_TYPES)) {
      if (totaux[cle]) rangee.append(bouton(cle, libelle, parcoursDisponibles[cle] || 0));
    }
    if (totalTrajets) rangee.append(bouton('__fleches', '➜ Trajets connus, tracés sur la carte', trajetsDisponibles));
    box.append(titre, aide, rangee);
  }

  function fillSavedSelect(id, values) {
    const select = document.getElementById(id);
    if (!select) return;
    const current = select.value;
    const first = select.options[0];
    select.replaceChildren(first);
    for (const value of [...new Set([...values, current].filter(Boolean))].sort((a, b) => a.localeCompare(b, 'fr'))) {
      const option = el('option', value);
      option.value = value;
      select.append(option);
    }
    select.value = [...select.options].some(option => option.value === current) ? current : '';
  }

  function applySavedFilters(focusParcours) {
    if (!savedAll) return;
    const value = id => document.getElementById(id)?.value || '';
    const nom = norm(value('sauves-nom')).trim(), prenom = norm(value('sauves-prenom')).trim();
    const ville = value('sauves-ville'), camp = value('sauves-camp');
    const all = [...savedAll.saved, ...savedAll.returned];
    const matchesText = ({ child }) =>
      (!nom || norm([child.nom, child.alias].join(' ')).includes(nom)) &&
      (!prenom || norm([child.prenom, child.alias].join(' ')).includes(prenom));
    const matchesTown = entry => !ville || entry.ville === ville;
    const matchesCamp = entry => !camp || entry.camps.includes(camp);
    const matchesType = entry => !parcoursFiltre || entry.type === parcoursFiltre;
    const hasRoute = entry => etapesOf(entry.record).length > 1;
    const matchesRoute = entry => !flechesSeules || hasRoute(entry);
    const filteredText = all.filter(matchesText);
    const options = filteredText.filter(entry => matchesType(entry) && matchesRoute(entry));
    fillSavedSelect('sauves-ville', options.filter(matchesCamp).map(entry => entry.ville));
    fillSavedSelect('sauves-camp', options.filter(matchesTown).flatMap(entry => entry.camps));

    const parcours = filteredText.filter(entry => matchesTown(entry) && matchesCamp(entry));
    const countTypes = entries => {
      const counts = {};
      for (const entry of entries) counts[entry.type] = (counts[entry.type] || 0) + 1;
      return counts;
    };
    renderParcoursBoutons(countTypes(parcours.filter(matchesRoute)), countTypes(all),
      parcours.filter(entry => matchesType(entry) && hasRoute(entry)).length, all.filter(hasRoute).length);
    if (typeof focusParcours === 'string') {
      document.querySelector('#sauves-parcours [data-parcours="' + focusParcours + '"]')?.focus();
    }
    const selected = options.filter(entry => matchesTown(entry) && matchesCamp(entry));
    const saved = selected.filter(entry => entry.type !== 'retour');
    const returned = selected.filter(entry => entry.type === 'retour');
    for (const [id, list] of [['sauves-caches', saved], ['sauves-revenus', returned]]) {
      const target = document.getElementById(id);
      target.replaceChildren();
      const p = el('p', '');
      list.forEach(({ record, child, ville: town }, i) => {
        if (i) p.append(' · ');
        p.append(newTabLink(nameOf(child), 'enfants.html#' + childId(record, child)));
        p.append(' ', el('small', '(' + (record.name || town || '') + ')'));
      });
      target.append(list.length ? p : el('p', 'Aucune fiche pour ces critères.'));
    }
    const total = savedAll.saved.length + savedAll.returned.length, shown = saved.length + returned.length;
    const compte = document.getElementById('sauves-compte');
    if (compte) compte.textContent = shown + ' enfant' + (shown > 1 ? 's' : '') + ' sur ' + total;
    drawSavedMap(saved, returned);
  }

  for (const id of ['sauves-nom', 'sauves-prenom']) document.getElementById(id)?.addEventListener('input', applySavedFilters);
  for (const id of ['sauves-ville', 'sauves-camp']) document.getElementById(id)?.addEventListener('change', applySavedFilters);
  document.getElementById('sauves-reset')?.addEventListener('click', () => {
    for (const id of ['sauves-nom', 'sauves-prenom', 'sauves-ville', 'sauves-camp']) {
      const input = document.getElementById(id);
      if (input) input.value = '';
    }
    parcoursFiltre = ''; flechesSeules = false;
    applySavedFilters();
    savedMap?.setView(france, 6);
  });

  // Carte des enfants sauvés : une pastille par enfant (verte : caché ou sauvé ; bleue : revenu de déportation).
  let savedMap = null, savedLayer = null;
  function drawSavedMap(saved, returned) {
    const box = document.getElementById('carte-sauves');
    if (!box || typeof L === 'undefined') return;
    if (!savedMap) {
      savedMap = L.map(box, { scrollWheelZoom: false }).setView(france, 6);
      savedMap.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
      L.tileLayer('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&STYLE=normal&FORMAT=image/png&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}', {
        attribution: '© <a href="https://www.ign.fr/">IGN</a> – Géoplateforme',
        maxZoom: 19
      }).addTo(savedMap);
      savedLayer = L.layerGroup().addTo(savedMap);
    }
    savedLayer.clearLayers();
    // Trajets : une flèche par étape (origine → refuge → suite), une seule fois par dossier.
    const traces = new Set();
    for (const { record, child } of [...saved, ...returned]) {
      const etapes = etapesOf(record);
      if (etapes.length < 2 || traces.has(record.id)) continue;
      traces.add(record.id);
      drawTrajet(savedLayer, etapes, record, child);
    }
    const perPoint = new Map();
    for (const [list, color] of [[saved, '#16803d'], [returned, '#2563eb']]) {
      for (const { record, child } of list) {
        if (!record.point) continue;
        const key = record.point.join(',');
        const rank = perPoint.get(key) || 0;
        perPoint.set(key, rank + 1);
        // pastilles d’un même lieu disposées en spirale pour rester cliquables
        const angle = rank * 2.4, radius = rank ? 0.0025 * Math.sqrt(rank) : 0;
        const point = [record.point[0] + radius * Math.sin(angle), record.point[1] + radius * Math.cos(angle) * 1.4];
        const marker = L.circleMarker(point, { radius: 7, color, weight: 2, fillColor: color, fillOpacity: .75 }).addTo(savedLayer);
        marker.bindTooltip(nameOf(child));
        marker.bindPopup(() => savedPopup(record, child), { maxWidth: 260, maxHeight: 300 });
      }
    }
  }

  // Flèche entre deux étapes : ligne courbe légère et pointe de flèche à l’arrivée.
  function drawTrajet(layer, etapes, record, child) {
    const latlngs = [];
    for (let i = 0; i < etapes.length - 1; i++) {
      const [a, b] = [etapes[i].point, etapes[i + 1].point];
      const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      const dx = b[1] - a[1], dy = b[0] - a[0];
      const bend = 0.15;
      const ctrl = [mid[0] + dx * bend, mid[1] - dy * bend];
      const seg = [];
      for (let k = 0; k <= 20; k++) {
        const s = k / 20;
        seg.push([(1 - s) * (1 - s) * a[0] + 2 * (1 - s) * s * ctrl[0] + s * s * b[0], (1 - s) * (1 - s) * a[1] + 2 * (1 - s) * s * ctrl[1] + s * s * b[1]]);
      }
      latlngs.push(seg);
      const fin = seg[seg.length - 1], avant = seg[seg.length - 4];
      const angle = Math.atan2(fin[0] - avant[0], (fin[1] - avant[1]) * Math.cos(fin[0] * Math.PI / 180));
      const taille = 0.22, ouverture = 0.45;
      const pointe = [fin,
        [fin[0] - taille * Math.sin(angle - ouverture), fin[1] - taille * Math.cos(angle - ouverture) / Math.cos(fin[0] * Math.PI / 180)],
        [fin[0] - taille * Math.sin(angle + ouverture), fin[1] - taille * Math.cos(angle + ouverture) / Math.cos(fin[0] * Math.PI / 180)]];
      L.polygon(pointe, { color: '#b45309', weight: 1, fillColor: '#f59e0b', fillOpacity: .95 }).addTo(layer);
    }
    const ligne = L.polyline(latlngs, { color: '#b45309', weight: 3, opacity: .85 }).addTo(layer);
    const texte = etapes.map(e => e.lieu).join(' → ');
    ligne.bindTooltip(texte, { sticky: true });
    ligne.bindPopup(() => savedPopup(record, child), { maxWidth: 260, maxHeight: 300 });
    for (const e of etapes) {
      if (e.role === 'origine' || e.role === 'frontiere') {
        L.circleMarker(e.point, { radius: 5, color: '#b45309', weight: 2, fillColor: '#fff', fillOpacity: 1 })
          .bindTooltip(e.role === 'origine' ? 'Départ : ' + e.lieu : e.lieu).addTo(layer);
      }
    }
  }

  // Photos des Justes d’un dossier (Comité français pour Yad Vashem), affichées avec leur légende et leur source.
  function justesOf(record, child) {
    if (child.justes_lies?.length) return child.justes_lies;
    const dossierUrl = (record.sources || []).find(url => /yadvashem-france\.org\/dossier\/nom\//.test(url || ''));
    const dossier = record.dossier || (dossierUrl ? decodeURIComponent(dossierUrl.split('/dossier/nom/')[1].replace(/\/.*$/, '')) : '');
    if (!dossier || !(record.justes || []).length) return [];
    return record.justes.flatMap(nom => String(nom).split(/\s*;\s*/)).filter(Boolean).map(nom => ({ nom, dossier }));
  }

  let justesPhotoData;
  function loadJustesPhotoData() {
    if (!justesPhotoData) {
      const library = new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = avecVersion('justes-photographies.js');
        script.onload = () => resolve({
          portraits: portraitsJustes, enfants: photosPersonnesAidees, dossiers: photosDossiersJustes
        });
        script.onerror = reject;
        document.head.append(script);
      });
      const index = fetch(avecVersion('justes-france.json')).then(response => {
        if (!response.ok) throw new Error('Index des Justes indisponible');
        return response.json();
      });
      justesPhotoData = Promise.all([library, index]).then(([photos, data]) => {
        const personnes = new Map();
        for (const entry of data.personnes) {
          const dossier = String(entry[4]).toUpperCase();
          if (!personnes.has(dossier)) personnes.set(dossier, []);
          personnes.get(dossier).push(entry);
        }
        return { ...photos, personnes };
      }).catch(() => null);
    }
    return justesPhotoData;
  }

  function portraitsDesJustes(data, justes) {
    const photos = new Map();
    for (const { dossier, nom } of justes) {
      const personnes = data.personnes.get(String(dossier).toUpperCase()) || [];
      const mots = new Set(norm(nom).split(/[^\p{L}\p{N}]+/u));
      for (const [slug, famille, prenom] of personnes) {
        const portrait = data.portraits[slug];
        if (!portrait?.image) continue;
        const identite = norm(prenom + ' ' + famille).split(/[^\p{L}\p{N}]+/u);
        if (!identite.every(mot => mots.has(mot))) continue;
        const nomComplet = prenom + ' ' + famille;
        const photoExistante = photos.get(portrait.image);
        if (photoExistante) {
          if (!photoExistante.legende.split(' et ').includes(nomComplet)) photoExistante.legende += ' et ' + nomComplet;
          continue;
        }
        photos.set(portrait.image, {
          image: portrait.image, legende: nomComplet,
          source: portrait.credit || 'Galerie des Justes du projet',
          url: portrait.url || './?vue=justes&dossier=' + encodeURIComponent(dossier) + '#justes'
        });
      }
    }
    if (!photos.size && justes.some(juste => String(juste.dossier) === '13171')) {
      const photo = data.dossiers['13171']?.find(item => item.legende === 'Epoux Gubian');
      if (photo?.image) photos.set(photo.image, { ...photo, source: photo.credit });
    }
    return [...photos.values()];
  }

  function photoEnfantDuDossier(data, child, justes) {
    const nom = norm(nameOf(child));
    for (const { dossier } of justes) {
      const cle = String(dossier).toUpperCase();
      if (cle === '12507' && ['josette danon', 'gerard danon'].includes(nom)) {
        const photo = data.enfants[cle];
        if (photo?.image) return { ...photo, source: photo.credit };
      }
      if (cle === '13171' && nom === 'jacob bitton') {
        const photo = data.dossiers[cle]?.find(item => item.legende === 'Les deux enfants David et Jacob');
        if (photo?.image) return { ...photo, source: photo.credit };
      }
      if (cle === '14558' && nom === 'david bitton') {
        const photo = data.dossiers[cle]?.find(item => item.legende === 'David Bitton, personne sauvée, 1981-1982');
        if (photo?.image) return {
          ...photo, source: 'Comité français pour Yad Vashem',
          url: 'https://yadvashem-france.org/dossier/nom/14558/'
        };
      }
    }
    return null;
  }

  function appendSauveurs(card, record, child, enfantSansPortrait) {
    const justes = justesOf(record, child);
    if (!justes.length) return;
    const box = el('section', '');
    box.style.cssText = 'margin:14px 0;padding:12px 14px;border:2px solid #16803d;border-radius:8px;background:#f3faf4';
    const nbJustes = justes.reduce((n, juste) => n + String(juste.nom).split(/\s*;\s*|\s+et\s+/).filter(Boolean).length, 0);
    const aideDocumentee = justes.some(juste => juste.relation === 'aidé');
    const titre = el('h3', aideDocumentee ? 'Aide documentée de Justes parmi les Nations' : nbJustes > 1 ? 'Sauvé grâce à des Justes parmi les Nations' : 'Sauvé grâce à un Juste parmi les Nations');
    titre.style.cssText = 'margin:0 0 6px;color:#14532d';
    box.append(titre);
    if (record.faits) box.append(el('p', record.faits));
    const lieu = record.commune || record.lieu;
    if (lieu && !aideDocumentee) box.append(el('p', 'Lieu du sauvetage : ' + lieu));
    const dossiers = [...new Set(justes.map(juste => juste.dossier))];
    for (const juste of justes) {
      const ligne = el('p', '');
      ligne.style.margin = '8px 0 2px';
      const nom = el('strong', juste.nom);
      ligne.append(nom);
      box.append(ligne);
    }
    const portraits = el('div', '');
    portraits.className = 'enfant-portraits-justes';
    box.append(portraits);
    loadJustesPhotoData().then(data => {
      if (!data || !box.isConnected) return;
      const photos = portraitsDesJustes(data, justes);
      appendJustesPhotos(portraits, { photos_justes: photos });
      if (enfantSansPortrait) {
        const photo = photoEnfantDuDossier(data, child, justes);
        if (photo) enfantSansPortrait.append(figureEnfant(photo));
      }
    });
    for (const dossier of dossiers) {
      const actions = el('p', '');
      actions.style.cssText = 'display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0';
      const fiche = newTabLink('Voir la fiche des Justes sur notre site', './?vue=justes&dossier=' + encodeURIComponent(dossier) + '#justes');
      fiche.style.cssText = 'display:inline-block;padding:7px 12px;border-radius:6px;background:#16803d;color:#fff;text-decoration:none;font-weight:600';
      const yv = newTabLink('Dossier ' + dossier + ' · Comité français pour Yad Vashem ↗', 'https://yadvashem-france.org/dossier/nom/' + encodeURIComponent(dossier) + '/');
      yv.style.alignSelf = 'center';
      actions.append(fiche, yv);
      box.append(actions);
    }
    card.append(box);
  }

  function appendJustesPhotos(target, record, small) {
    for (const photo of record.photos_justes || []) {
      const figure = el('figure', '');
      figure.style.cssText = 'display:inline-block;margin:4px 8px 4px 0;max-width:' + (small ? '110px' : '160px');
      const img = el('img', '');
      img.src = photo.image;
      img.alt = 'Photographie de ' + (photo.legende || 'Juste parmi les Nations');
      img.style.cssText = 'width:100%;height:auto;display:block';
      img.loading = 'lazy';
      const caption = el('figcaption', photo.legende || '');
      caption.style.fontSize = '.75rem';
      caption.append(el('br', ''), newTabLink(photo.source || 'Source', photo.url));
      figure.append(img, caption);
      target.append(figure);
    }
  }

  function savedPopup(record, child) {
    const box = el('div', '');
    box.append(el('strong', nameOf(child)));
    const age = child.age_evenement ?? convoyAge(child) ?? child.age;
    const facts = [age != null ? ageLabel(Number(age)) + (child.age_repere ? ' ' + child.age_repere : '') : '',
      child.naissance ? 'Naissance : ' + child.naissance : ''].filter(Boolean).join(' · ');
    if (facts) box.append(el('p', facts));
    const photo = (child.photos || []).find(item => item.image);
    if (photo) {
      const img = el('img', '');
      img.src = photo.image;
      img.alt = photo.legende || nameOf(child);
      img.style.cssText = 'max-width:100%;max-height:160px;display:block;margin:4px 0';
      box.append(img, el('small', photo.source || ''));
    }
    box.append(el('p', record.name || record.lieu || ''));
    if (returnedFrom(child)) box.append(el('p', child.retour));
    else if (child.statut && !child.justes_lies?.length) box.append(el('p', child.statut));
    for (const juste of child.justes_lies || []) {
      const line = el('p', juste.relation === 'aidé' ? 'Aide apportée par ' : 'Sauvé par ');
      line.append(newTabLink(juste.nom, './?vue=justes&dossier=' + encodeURIComponent(juste.dossier) + '#justes'));
      line.append(' · ', newTabLink('dossier ' + juste.dossier, 'https://yadvashem-france.org/dossier/nom/' + encodeURIComponent(juste.dossier) + '/'));
      box.append(line);
    }
    appendJustesPhotos(box, record, true);
    const open = el('button', 'Ouvrir la fiche');
    open.type = 'button';
    open.onclick = () => openBiography(record, child);
    box.append(open);
    return box;
  }

  function childMatchesFilters({ record: origin, child }) {
    return [...childCategories(origin, child)].some(category => activeCategories.has(category));
  }

  function updateYearLabel() {
    const label = year.value === allYears ? 'Toute la période' : year.value;
    yearLabel.textContent = label;
    year.setAttribute('aria-valuetext', label);
  }

  const frenchMonths = ['janvier', 'fevrier', 'mars', 'avril', 'mai', 'juin',
    'juillet', 'aout', 'septembre', 'octobre', 'novembre', 'decembre'];

  function birthDateISO(value) {
    if (/^\d{4}-\d{2}-\d{2}$/.test(value || '')) return value;
    const match = norm(value).trim().match(/^(\d{1,2})(?:er)? ([a-z]+) (\d{4})$/);
    if (!match) return null;
    const month = frenchMonths.indexOf(match[2]) + 1;
    return month ? [match[3], String(month).padStart(2, '0'), match[1].padStart(2, '0')].join('-') : null;
  }

  function convoyAge(child) {
    const birth = birthDateISO(child.naissance);
    const departure = convoyDates.get(String(child.convoi));
    if (!birth || !departure || birth > departure) return null;
    return Number(departure.slice(0, 4)) - Number(birth.slice(0, 4)) -
      Number(departure.slice(5) < birth.slice(5));
  }

  function ageLabel(age) {
    return age === 0 ? 'moins d’un an' : age === 1 ? '1 an' : age + ' ans';
  }

  function nameWithAge(child) {
    const age = child.age_evenement ?? convoyAge(child) ?? child.age;
    return nameOf(child) + ' · ' + (age == null ? 'âge non documenté' : ageLabel(Number(age)));
  }

  // Devenir affiché dans la liste : déporté, revenu ou sauvé, pour que la colonne reflète les filtres.
  // Sort d’un enfant déporté, d’après les chiffres des sources de référence ; vocabulaire déclaratif du Journal officiel (« mort en déportation ») :
  // Serge Klarsfeld estime à environ 300 les survivants parmi les 11 400 enfants déportés de France,
  // presque tous des adolescents des derniers convois de 1944 ; aucun ou presque aucun enfant de moins
  // de 12 ans n’a survécu (hors Bergen-Belsen).
  function returnedFrom(child) {
    return Boolean(child.retour) && !/^\s*aucun|non rentr|pas revenu/i.test(child.retour);
  }

  function deportationOutcome(child) {
    if (returnedFrom(child)) return 'revenu';
    const text = [child.statut, child.devenir, child.parcours, child.retour].filter(Boolean).join(' ');
    if (/assassin|gaz[ée]|mort[e]? (?:à|en) d[ée]portation|extermin|aucun retour/i.test(text)) return 'assassine';
    const route = convoyRoutes.get(String(child.convoi));
    const camp = String(child.camp || route?.destinations?.[0] || '');
    if (/bergen/i.test(camp)) return 'inconnu';
    const departure = convoyDates.get(String(child.convoi)) || '';
    const age = child.age_evenement ?? convoyAge(child);
    if (/sobibor/i.test(camp)) return 'assassine';
    if (age != null && age < 12) return 'assassine';
    if (age != null && age < 16 && departure.startsWith('1942')) return 'assassine';
    return 'inconnu';
  }

  function childFate(record, child) {
    const text = [child.statut, child.devenir, child.parcours].filter(Boolean).join(' ');
    if (returnedFrom(child)) return { label: 'revenu de déportation', color: colors.plaque };
    if (child.convoi != null) {
      const route = convoyRoutes.get(String(child.convoi));
      const camp = child.camp || route?.destinations?.[0];
      const lieu = camp ? ' à ' + camp : '';
      const label = deportationOutcome(child) === 'assassine'
        ? 'mort en déportation' + lieu + ' · convoi ' + child.convoi
        : 'déporté' + lieu + ' · convoi ' + child.convoi + ' · retour non attesté';
      return { label, color: colors.rafle };
    }
    if (/tu[ée] en France|mort dans un camp|mort le/i.test(text)) return { label: 'mort en France', color: colors.rafle };
    if (/d[ée]port|arr[êe]t[ée]|intern[ée]/i.test(text)) return { label: 'arrêté ou déporté', color: colors.rafle };
    if (childCategories(record, child).has('refuge')) return { label: 'caché et sauvé', color: colors.refuge };
    return null;
  }

  function childCard(record, child) {
    const button = el('button', nameWithAge(child));
    const fate = childFate(record, child);
    if (fate) {
      const tag = el('span', fate.label);
      tag.style.cssText = 'display:block;font-size:.8rem;font-weight:600;color:' + fate.color;
      button.append(tag);
      button.style.borderLeft = '4px solid ' + fate.color;
    }
    button.type = 'button';
    button.className = 'enfant-resultat';
    button.id = childId(record, child);
    button.setAttribute('aria-haspopup', 'dialog');
    button.onclick = () => openBiography(record, child);
    return button;
  }

  function figureEnfant(photo) {
    const figure = el('figure', '');
    figure.className = 'enfant-portrait';
    const img = el('img', '');
    img.src = photo.image;
    img.alt = photo.legende;
    const caption = el('figcaption', photo.legende);
    caption.append(el('br', ''), newTabLink(photo.source, photo.url));
    figure.append(img, caption);
    return figure;
  }

  function openBiography(record, child) {
    dialogName.textContent = nameOf(child);
    const card = dialogContent;
    const portraits = el('div', '');
    const photos = (child.photos || []).filter(photo => photo.image);
    portraits.append(...photos.map(figureEnfant));
    card.replaceChildren(el('p', child.statut || 'Parcours individuel à compléter.'), portraits);

    function section(title, values) {
      const known = values.filter(Boolean);
      if (known.length) card.append(el('h3', title), ...known.map(value => el('p', value)));
    }

    const birth = /^\d{4}-\d{2}-\d{2}$/.test(child.naissance || '') ? formatDate(child.naissance) : child.naissance;
    const departureAge = convoyAge(child);
    section('Identité', [
      birth || child.lieu_naissance ? 'Naissance — ' + [birth, child.lieu_naissance].filter(Boolean).join(' · ') : '',
      child.age_evenement != null ? 'Âge ' + child.age_repere + ' — ' + ageLabel(child.age_evenement) : '',
      child.age_evenement == null && departureAge !== null ? 'Âge au départ du convoi — ' + ageLabel(departureAge) : '',
      child.age != null ? 'Âge indiqué sur la plaque — ' + ageLabel(Number(child.age)) : '',
      child.alias ? 'Autre nom ou graphie — ' + child.alias : '',
      child.parcours_ose ? 'Listes de l’OSE — ' + child.parcours_ose : ''
    ]);
    appendSauveurs(card, record, child, photos.length ? null : portraits);
    {
      const etapes = etapesOf(record);
      const p = parcoursOf(record);
      if (p && childCategories(record, child).has('refuge')) {
        const box = el('section', '');
        box.style.cssText = 'margin:10px 0 14px;padding:10px 14px;border-left:4px solid #b45309;background:#fffbeb';
        const h = el('h3', 'Parcours');
        h.style.cssText = 'margin:0 0 4px;color:#92400e';
        box.append(h, el('p', 'Type de refuge : ' + (PARCOURS_TYPES[parcoursType(record, child, false)] || 'à préciser')));
        if (etapes.length > 1) {
          box.append(el('p', 'Étapes connues : ' + etapes.map(e => e.lieu).join(' ➜ ')));
          box.append(el('p', 'Le trajet est tracé par une flèche sur la carte « Ils ont été sauvés ».'));
        }
        card.append(box);
      }
    }
    section('École et classe', [child.scolarite]);
    section('Famille', [child.famille]);
    for (const relative of child.fiches_liees || []) {
      const place = records.find(item => item.id === (relative.lieu || record.id));
      const person = [...(place?.enfants || []), ...(place?.proches || [])].find(item => nameOf(item) === relative.nom);
      if (!person) continue;
      const line = el('p', '');
      line.append(newTabLink(relative.relation + ' · ' + relative.nom, 'enfants.html#' + childId(place, person)));
      if (relative.source) line.append(' · ', newTabLink(relative.source.nom, relative.source.url));
      card.append(line);
    }
    section('Parcours', [child.parcours]);
    const convoy = String(child.convoi ?? '');
    const date = convoyDates.get(convoy);
    const route = convoyRoutes.get(convoy);
    section('Déportation', [
      convoy ? 'Convoi n° ' + convoy + (date ? ' · départ le ' + formatDate(date) : '') : '',
      route?.destinations.length ? 'Destination du convoi — ' + route.destinations.join(', ') : '',
      child.camp ? 'Camp ou lieu attesté pour cet enfant — ' + child.camp :
        convoy ? 'Camp ou lieu individuel à documenter.' : ''
    ]);
    if (route) {
      card.append(newTabLink('Ouvrir la fiche du convoi', 'trains.html#' + encodeURIComponent(route.id)));
    }
    section('Devenir et retour', [
      child.devenir,
      child.retour,
      child.apres_guerre,
      convoy && !returnedFrom(child) && !child.devenir ? (deportationOutcome(child) === 'assassine'
        ? 'Mort en déportation. Aucun retour n’est connu : selon Serge Klarsfeld, aucun ou presque aucun enfant de moins de 12 ans n’a survécu, et seuls environ 300 des 11 400 enfants déportés de France sont revenus.'
        : 'Aucun retour attesté dans les sources consultées. Selon Serge Klarsfeld, environ 300 des 11 400 enfants déportés de France ont survécu, surtout des adolescents des convois de 1944 ; à vérifier dans le Mémorial des 3943 rescapés juifs de France (2018).') : ''
    ]);

    const companions = convoy ? childrenAt(record).filter(({ child: other }) =>
      other !== child && String(other.convoi) === convoy) : [];
    if (companions.length) {
      const group = el('details', '');
      group.append(el('summary', 'Même lieu et même convoi · ' + companions.length + ' autres fiches'));
      for (const { record: origin, child: other } of companions) {
        const line = el('p', '');
        line.append(newTabLink(nameWithAge(other), 'enfants.html#' + childId(origin, other)));
        const source = other.sources?.[0];
        if (source) line.append(' · ', newTabLink('Source nominative', source));
        group.append(line);
      }
      card.append(group);
    }

    const photoLinks = child.photos?.filter(photo => !photo.image) || [];
    if (photoLinks.length) {
      card.append(el('h3', 'Photographies d’archives'));
      for (const photo of photoLinks) {
        const line = el('p', '');
        line.append(newTabLink(photo.legende, photo.url), ' · ' + photo.source);
        card.append(line);
      }
    }
    if (child.documents?.length) {
      card.append(el('h3', 'Documents d’archives'));
      for (const doc of child.documents) {
        const line = el('p', '');
        line.append(newTabLink(doc.legende, doc.url), ' · ' + doc.source);
        card.append(line);
      }
    }
    section('Lieu associé', [child.lieu_personnel || record.name, child.lieu_personnel ? '' : record.faits,
      child.recoupement ? 'Recoupement — ' + child.recoupement : '']);
    if (record.chronologie?.length) {
      card.append(newTabLink('Ouvrir la chronologie de toute la famille', 'enfants.html#lieu-' + record.id));
    }
    for (const id of child.lieux_associes || []) {
      const other = records.find(item => item.id === id);
      if (!other) continue;
      const p = el('p', 'Autre lieu documenté : ');
      p.append(newTabLink(other.name, 'enfants.html#lieu-' + other.id));
      card.append(p);
    }
    if (!child.lieu_personnel) appendLocation(card, record);
    appendSources(card, [...new Set([...(child.sources || []), ...(record.sources || [])])]);
    if (!dialog.open) dialog.showModal();
    dialog.scrollTop = 0;
  }

  function formatDate(date) {
    return new Date(date + 'T12:00:00').toLocaleDateString('fr-FR', { dateStyle: 'long' });
  }

  function placeCard(record) {
    const card = el('article', '');
    card.className = 'card';
    card.id = 'lieu-' + record.id;
    card.append(el('small', record.categories.map(category => labels[category]).join(' · ')));
    card.append(el('h3', record.name));
    if (record.address && record.address !== record.name) card.append(el('p', record.address));
    if (record.date) card.append(el('p', formatDate(record.date)));
    if (record.faits) card.append(el('p', record.faits));
    if (record.categories.includes('plaque')) {
      card.append(el('p', 'Adresse de la plaque. Le lieu de l’arrestation et les noms restent à établir lorsqu’ils ne sont pas documentés.'));
    }
    if (record.chronologie?.length) {
      const timeline = el('ol', '');
      for (const entry of record.chronologie) {
        const item = el('li', '');
        item.append(el('strong', entry.date), ' · ' + entry.texte);
        if (entry.convoi) item.append(' ', newTabLink('Fiche du convoi', 'trains.html#' + entry.convoi));
        if (entry.source) item.append(' · ', newTabLink(entry.source.nom, entry.source.url));
        timeline.append(item);
      }
      card.append(el('h4', 'Chronologie de la famille Cherkasky–Marcou'), timeline);
      const family = el('p', 'Fiches de la famille : ');
      [...(record.enfants || []), ...(record.proches || [])].forEach((person, i) => {
        if (i) family.append(' · ');
        family.append(newTabLink(nameOf(person), 'enfants.html#' + childId(record, person)));
      });
      card.append(family);
    }
    appendJustes(card, record);
    const children = childrenInYear(record).filter(childMatchesFilters);
    if (children.length) {
      // Au-delà de 40 noms, la liste complète est dans le panneau (paginé) : évite de recréer des milliers de liens à chaque filtre.
      const p = el('p', 'Fiches nominatives : ');
      children.slice(0, 40).forEach(({ record: origin, child }, i) => {
        if (i) p.append(' · ');
        p.append(newTabLink(nameWithAge(child), 'enfants.html#' + childId(origin, child)));
      });
      if (children.length > 40) {
        p.append(' … ');
        p.append(newTabLink('voir les ' + children.length + ' fiches', 'enfants.html#lieu-' + record.id));
      }
      card.append(p);
    }
    appendLocation(card, record);
    appendSources(card, record.sources);
    return card;
  }

  function firstNamesOf(child) {
    const written = child.prenom || '';
    const name = written.replace(/\([^)]*\)/g, '').trim();
    const aliases = [...written.matchAll(/\(([\p{L}-]+)\)/gu)].map(match => match[1]);
    return name ? [...new Set([name, ...name.split(/\s+/), ...aliases])] : [];
  }

  function updateFirstNameChoice() {
    firstNameChoice.hidden = !criteriaInputs.some(input => input.value === 'prenom' && input.checked);
    if (firstNameChoice.hidden) firstName.value = '';
  }

  function setCriteria(value) {
    for (const input of criteriaInputs) input.checked = input.value === value;
    updateFirstNameChoice();
  }

  function matchingResults(record, criteria, words) {
    const matches = text => {
      const normalized = norm(text);
      return words.every(word => normalized.includes(word));
    };
    const locationText = [record.name, record.address, record.departement].join(' ');
    const normalizeName = text => norm(text).replace(/\bsamy\b/g, 'sami');
    const nameWords = words.map(normalizeName);
    const matchesName = text => {
      const normalized = normalizeName(text);
      return nameWords.every(word => normalized.includes(word));
    };
    const children = childrenInYear(record).filter(childMatchesFilters).filter(({ child }) => {
      const givenNames = firstNamesOf(child);
      const byName = criteria.has('nom') && matchesName([...givenNames, nameOf(child), child.alias].join(' '));
      const matchesFirstName = matchesName(givenNames.join(' '));
      if (criteria.has('prenom') && firstName.value) {
        const selectedName = normalizeName(firstName.value);
        return givenNames.some(name => normalizeName(name) === selectedName) && (byName || matchesFirstName);
      }
      return byName || (criteria.has('prenom') && matchesFirstName);
    });
    const place = criteria.has('lieu') && matches(locationText);
    const plaque = criteria.has('plaque') && record.categories.includes('plaque') &&
      matches([locationText, record.faits, 'plaque commémorative'].join(' '));
    return { children, place, plaque };
  }

  let matchesByPlace = new Map();

  // Fermer la fiche d’un lieu : un second clic sur la pastille, la croix de la bulle, le bouton « Fermer » ou la touche Échap.
  function deselectPlace() {
    if (!selected) return;
    const marker = markers.get(selected);
    selected = null;
    childLimit = pageSize;
    marker?.closePopup();
    draw();
  }

  function renderPanel() {
    panel.replaceChildren();
    const shortlist = selected ? visible.filter(record => record.id === selected) : visible;
    const place = selected ? shortlist[0] : null;
    selection.replaceChildren();
    if (place) {
      const clear = el('button', 'Afficher tous les résultats du filtre');
      clear.type = 'button';
      clear.onclick = deselectPlace;
      const fermer = el('button', '✕ Fermer');
      fermer.type = 'button';
      fermer.className = 'fermer-lieu';
      fermer.setAttribute('aria-label', 'Fermer la fiche de ce lieu et revenir à tous les résultats');
      fermer.onclick = deselectPlace;
      const entete = el('div', '');
      entete.className = 'selection-entete';
      entete.append(el('h4', place.name), fermer);
      selection.append(entete);
      if (place.date) selection.append(el('p', formatDate(place.date)));
      if (place.faits) selection.append(el('p', place.faits));
      appendJustes(selection, place);
      appendSources(selection, place.sources);
      selection.append(clear);
      selection.parentElement.scrollTop = 0;
    }
    const people = new Map();
    for (const record of shortlist) {
      const matches = matchesByPlace.get(record);
      const entries = place && (matches.place || matches.plaque) && !search.value.trim() ? childrenInYear(record).filter(childMatchesFilters) : matches.children;
      for (const entry of entries) people.set(entry.child, entry);
    }
    const children = [...people.values()].sort((a, b) =>
      [a.child.nom, a.child.prenom].join(' ').localeCompare([b.child.nom, b.child.prenom].join(' '), 'fr'));
    const places = shortlist.filter(record => matchesByPlace.get(record).place)
      .sort((a, b) => a.name.localeCompare(b.name, 'fr'));
    const plaques = shortlist.filter(record => matchesByPlace.get(record).plaque)
      .sort((a, b) => a.name.localeCompare(b.name, 'fr'));

    const counts = [];
    if (criteriaInputs.some(input => input.checked && ['nom', 'prenom'].includes(input.value)) || place) {
      counts.push(children.length + (children.length === 1 ? ' fiche nominative' : ' fiches nominatives'));
    }
    if (criteriaInputs.some(input => input.checked && input.value === 'lieu')) counts.push(places.length + ' lieu(x)');
    if (criteriaInputs.some(input => input.checked && input.value === 'plaque')) counts.push(plaques.length + ' plaque(s)');
    total.textContent = counts.join(' · ');

    if (children.length) panel.append(el('h4', 'Fiches nominatives'));
    children.slice(0, childLimit).forEach(({ record, child }) => panel.append(childCard(record, child)));
    if (children.length > childLimit) {
      const next = children[childLimit];
      const more = el('button', 'Afficher ' + Math.min(pageSize, children.length - childLimit) + ' fiches de plus');
      more.type = 'button';
      more.onclick = () => {
        childLimit += pageSize;
        renderPanel();
        document.getElementById(childId(next.record, next.child))?.focus();
      };
      panel.append(more);
    }
    for (const [title, group] of [['Lieux', places], ['Plaques commémoratives', plaques]]) {
      if (!group.length) continue;
      panel.append(el('h4', title));
      for (const record of group) {
        const card = el('details', '');
        card.append(el('summary', record.name));
        const link = newTabLink('Ouvrir la fiche du lieu', 'enfants.html#lieu-' + record.id);
        card.append(el('p', record.address || ''), el('p', record.faits || ''), link);
        appendJustes(card, record);
        appendLocation(card, record);
        appendSources(card, record.sources);
        card.open = selected === record.id;
        panel.append(card);
      }
    }
    if (!panel.childElementCount) panel.append(el('p', counts.length
      ? 'Aucun résultat dans cette sélection.'
      : 'Cochez Nom, Lieu ou Plaque pour afficher les résultats.'));
  }

  function draw() {
    const active = new Set([...document.querySelectorAll('.mapfilters input:checked')].map(input => input.value));
    activeCategories = active;
    const criteria = new Set(criteriaInputs.filter(input => input.checked).map(input => input.value));
    const words = norm(search.value).trim().split(/\s+/).filter(Boolean);
    matchesByPlace = new Map();
    for (const record of records) {
      if ((scope === 'paris' && !record.paris) ||
          !record.categories.some(category => active.has(category)) ||
          (!inYear(record.date) && !childrenInYear(record).length)) continue;
      const matches = matchingResults(record, criteria, words);
      if (matches.children.length || matches.place || matches.plaque) matchesByPlace.set(record, matches);
    }
    visible = [...matchesByPlace.keys()];
    if (!visible.some(record => record.id === selected)) selected = null;
    layer?.clearLayers();
    markers.clear();
    results.replaceChildren();
    const ordered = selected ? [...visible.filter(record => record.id === selected), ...visible.filter(record => record.id !== selected)] : visible;
    for (const record of ordered) {
      results.append(placeCard(record));
      if (!layer || !record.point) continue;
      const color = colors[record.categories.find(category => active.has(category))];
      const marker = L.circleMarker(record.point, { radius: 9, color, fillOpacity: .8, weight: 3 }).addTo(layer);
      const pop = el('div', '');
      const link = newTabLink('Ouvrir la fiche du lieu', 'enfants.html#lieu-' + record.id);
      pop.append(el('strong', record.name), el('p', record.categories.map(category => labels[category]).join(' · ')), link);
      marker.bindPopup(pop);
      // Croix de la bulle : on referme aussi la fiche du lieu (après coup, pour ne pas gêner le clic sur une autre pastille).
      marker.on('popupclose', () => setTimeout(() => {
        if (selected === record.id && !document.querySelector('#carte-enfants .leaflet-popup, .leaflet-popup')) deselectPlace();
      }, 0));
      marker.on('click', () => {
        if (selected === record.id && !marker.isPopupOpen()) { deselectPlace(); return; }
        selected = record.id;
        childLimit = pageSize;
        const card = document.getElementById('lieu-' + record.id);
        if (card) results.prepend(card);
        renderPanel();
      });
      markers.set(record.id, marker);
    }
    renderPanel();
  }

  function openChildHash() {
    const id = location.hash.slice(1);
    if (id.startsWith('lieu-')) {
      const record = records.find(item => 'lieu-' + item.id === id);
      if (!record) return;
      if (!visible.includes(record)) {
        scope = 'france';
        year.value = allYears;
        updateYearLabel();
        setCriteria('lieu');
        search.value = '';
        document.querySelectorAll('.mapfilters input').forEach(input => { input.checked = true; });
        draw();
      }
      selected = record.id;
      const card = document.getElementById(id);
      if (card) results.prepend(card);
      renderPanel();
      card?.scrollIntoView({ block: 'nearest' });
      return;
    }
    if (!id.startsWith('enfant-')) return;
    const record = records.find(item => [...(item.enfants || []), ...(item.proches || [])]
      .some(person => childId(item, person) === id));
    if (!record) return;
    const relative = record.proches?.find(person => childId(record, person) === id);
    if (relative) {
      openBiography(record, relative);
      return;
    }
    scope = 'france';
    year.value = allYears;
    updateYearLabel();
    setCriteria('nom');
    selected = null;
    childLimit = pageSize;
    search.value = nameOf(record.enfants.find(child => childId(record, child) === id));
    for (const input of document.querySelectorAll('.mapfilters input')) {
      if (record.categories.includes(input.value)) input.checked = true;
    }
    draw();
    document.getElementById(id)?.scrollIntoView({ block: 'nearest' });
    openBiography(record, record.enfants.find(child => childId(record, child) === id));
  }

  function reset(nextScope, criterion, center, zoom) {
    scope = nextScope;
    setCriteria(criterion);
    selected = null;
    childLimit = pageSize;
    search.value = '';
    document.querySelectorAll('.mapfilters input').forEach(input => { input.checked = true; });
    draw();
    map?.setView(center, zoom);
  }

  year.addEventListener('input', () => {
    updateYearLabel();
    childLimit = pageSize;
    draw();
  });
  function updateSearch() {
    selected = null;
    childLimit = pageSize;
    draw();
  }
  search.addEventListener('input', updateSearch);
  criteriaInputs.forEach(input => input.addEventListener('change', () => {
    updateFirstNameChoice();
    updateSearch();
  }));
  firstName.addEventListener('change', updateSearch);
  document.querySelectorAll('.mapfilters input').forEach(input => input.addEventListener('change', draw));
  document.getElementById('zoom-paris').onclick = () => reset('paris', 'plaque', paris, 12);
  document.getElementById('zoom-france').onclick = () => reset('france', 'lieu', france, 6);
  document.getElementById('enfant-reset').onclick = () => {
    year.value = allYears;
    updateYearLabel();
    reset('france', 'nom', france, 6);
  };
  window.addEventListener('hashchange', openChildHash);

  function plaque(address, point, id, facts) {
    return { id: 'paris-plaque-' + id, name: address, address, point, paris: true,
      categories: ['plaque'], faits: facts, sources: [parisSource] };
  }

  const inscription = 'Plaque à la mémoire des élèves juifs déportés.';
  const fallback = [
    plaque('Lycée Lamartine, 121 rue du Faubourg Poissonnière, Paris 9e', [48.878369, 2.349089], 'lamartine', inscription),
    plaque('15 rue Neuve Saint-Pierre, Paris 4e', [48.853794, 2.363125], 'saint-pierre', inscription),
    plaque('82 rue de Ménilmontant, Paris 20e', [48.868896, 2.390797], 'menilmontant', inscription),
    plaque('9–11 rue de Lesseps, Paris 20e', [48.859058, 2.399708], 'lesseps', inscription)
  ];
  const lyon = {
    id: 'lyon-paul-painleve', name: 'Plaque de l’école Paul-Painlevé · Lyon',
    address: '164 rue Pierre-Corneille, 69003 Lyon', categories: ['plaque'],
    faits: 'Plaque à la mémoire des enfants de l’école déportés en 1943 et 1944.',
    sources: ['https://www.deportesdelyon.fr/commemorations']
  };
  const chambon = {
    id: 'chambon-darcissac', name: 'Établissement de Roger Darcissac · Le Chambon-sur-Lignon',
    address: 'Le Chambon-sur-Lignon, Haute-Loire', approximate: true, categories: ['ecole', 'refuge'],
    faits: 'Roger Darcissac scolarise et protège Serge Sobelman au Chambon-sur-Lignon.',
    enfants: [{
      prenom: 'Serge', nom: 'Sobelman', statut: 'Protégé et scolarisé.'
    }],
    justes: ['Roger Darcissac'], sources: ['https://yadvashem-france.org/dossier/nom/3905/']
  };
  try {
    const response = await fetch('trains-deportation.json');
    if (!response.ok) throw Error();
    const data = await response.json();
    const campNames = new Map(data.camps.map(camp => [camp.id, camp.nom]));
    for (const train of data.trains) {
      if (train.famille !== 'juifs') continue;
      const number = train.numero.match(/^Convoi n° (\d+)(?: \((\d+)\))?$/);
      for (const key of number?.slice(1).filter(Boolean) || []) {
        const previous = convoyDates.get(key);
        convoyDates.set(key, previous === undefined || previous === train.dateDepart ? train.dateDepart : null);
        const previousRoute = convoyRoutes.get(key);
        convoyRoutes.set(key, previousRoute === undefined || previousRoute?.id === train.id ? {
          id: train.id,
          depart: train.depart || '',
          destinations: (train.destinations || []).map(id => campNames.get(id)).filter(Boolean)
        } : null);
      }
    }
  } catch {
    yearLabel.after(el('small', 'Dates des convois indisponibles. Le filtre utilise les événements datés du corpus.'));
  }

  records = [lyon, chambon, ...fallback];
  try {
    const optionalJSON = path => fetch(avecVersion(path)).then(result => result.ok ? result.json() : {}).catch(() => ({}));
    const [response, biographies, avignon, memorial, paris20, paca, sauves, alpes, parcours] = await Promise.all([
      fetch(avecVersion('docs/enfants-corpus-pilote.json')),
      optionalJSON('docs/enfants-biographies.json'),
      optionalJSON('docs/enfants-avignon.json'),
      optionalJSON('docs/enfants-memorial.json'),
      optionalJSON('docs/enfants-paris-20.json'),
      optionalJSON('docs/enfants-paca.json'),
      optionalJSON('docs/enfants-sauves.json'),
      optionalJSON('docs/enfants-alpes-sud.json'),
      optionalJSON('docs/enfants-parcours.json')
    ]);
    parcoursData = parcours || {};
    if (!response.ok) throw Error();
    const data = await response.json();
    records.unshift(...data.records.map(item => ({
      ...item, categories: ['lieu_accueil', 'ecole', 'institution_scolaire'].includes(item.type) ? ['refuge'] : ['ecole'],
      ...metadata[item.id], ...item, name: item.name || metadata[item.id]?.name || item.lieu || 'Lieu à identifier'
    })), ...(avignon.records || []));
    records.push(...(memorial.records || []), ...(paris20.records || []), ...(paca.records || []), ...(sauves.records || []), ...(alpes.records || []));
    for (const record of records) {
      for (const child of record.enfants || []) {
        const biography = biographies[record.id]?.[nameOf(child)];
        const school = paca.biographies?.[record.id]?.[nameOf(child)] ?? paris20.biographies?.[record.id]?.[nameOf(child)]
          ?? alpes.biographies?.[record.id]?.[nameOf(child)];
        if (!biography && !school) continue;
        const sources = [...new Set([...(school?.sources || []), ...(biography?.sources || []), ...(child.sources || [])])];
        const lieux_associes = [...new Set([...(child.lieux_associes || []), ...(biography?.lieux_associes || []), ...(school?.lieux_associes || [])])];
        Object.assign(child, biography, school, { sources, lieux_associes });
      }
    }
  } catch {
    results.before(el('p', 'Les fiches du corpus pilote sont temporairement indisponibles.'));
  }
  for (const record of records) {
    for (const child of record.enfants || []) {
      for (const id of new Set(child.lieux_associes || [])) {
        if (!linkedChildren.has(id)) linkedChildren.set(id, []);
        linkedChildren.get(id).push({ record, child });
      }
    }
  }
  const samePoint = (a, b) => a.point && b.point &&
    Math.abs(a.point[0] - b.point[0]) < .00015 && Math.abs(a.point[1] - b.point[1]) < .00015;
  const parisCurated = records.filter(record => record.paris && !fallback.includes(record));
  records = records.filter(record => !fallback.includes(record) ||
    !parisCurated.some(curated => curated.categories.includes('plaque') && samePoint(curated, record)));
  const names = new Map();
  for (const record of records) {
    for (const child of record.enfants || []) {
      for (const name of firstNamesOf(child)) {
        const key = norm(name);
        if (!names.has(key)) names.set(key, name);
      }
    }
  }
  for (const [key, name] of [...names].sort((a, b) => a[1].localeCompare(b[1], 'fr'))) {
    const option = el('option', name);
    option.value = key;
    firstName.append(option);
  }
  const countParisPlaques = () => records.filter(record => record.paris && record.categories.includes('plaque')).length;
  draw();
  renderSaved();
  openChildHash();
  status.textContent = countParisPlaques() + ' plaques de Paris disponibles · chargement du catalogue…';

  try {
    const items = [];
    let offset = 0;
    for (let page = 0; page < 20; page++) {
      const url = new URL('https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/plaques_commemoratives_1939-1945/records');
      url.searchParams.set('limit', '100');
      url.searchParams.set('offset', String(offset));
      const response = await fetch(url);
      if (!response.ok) throw Error();
      const data = await response.json();
      const batch = data.results || [];
      items.push(...batch);
      offset += batch.length;
      if (!batch.length || offset >= data.total_count) break;
    }
    const found = new Map();
    for (const row of items) {
      if (!/\b(?:eleves|ecolier\w*|lyceen\w*|enfants?)\b.*\bdeport/.test(norm(row.commemore))) continue;
      // Paris Data a renommé le champ des coordonnées (geo_point_2d -> xy) ; le code postal est parfois dans « empty ».
      const postal = /^750\d\d$/.test(String(row.empty || '')) ? String(row.empty) : '';
      const address = typeof row.adresse_complete === 'string' && postal && !/750\d\d/.test(row.adresse_complete)
        ? row.adresse_complete.trim() + ' ' + postal + ' Paris' : row.adresse_complete;
      const g = row.geo_point_2d || row.xy || row.geom || row.geo_point;
      const pair = g?.geometry?.coordinates || g?.coordinates;
      const lat = Number(g?.lat ?? pair?.[1]);
      const lon = Number(g?.lon ?? pair?.[0]);
      if (typeof address !== 'string' || !address.trim() || !(lat > 48.8 && lat < 49 && lon > 2.2 && lon < 2.5)) continue;
      const key = lat.toFixed(5) + '-' + lon.toFixed(5);
      if (!found.has(key)) found.set(key, plaque(address, [lat, lon], key, row.commemore));
    }
    if (!found.size) throw Error();
    function addressKey(address) {
      const match = norm(address).match(/\b(\d{1,4}(?:\s*bis|\s*ter)?)[\s,]+((?:rue|place|avenue|boulevard|impasse|passage|allee|square)\s+.+?)\s+750(\d{2})\b/);
      return match ? match.slice(1).join(' ').replace(/[^a-z0-9]/g, '') : null;
    }
    const known = records.filter(record => record.paris);
    const schoolAddresses = new Map();
    for (const record of known) {
      if (!record.categories.includes('ecole')) continue;
      const key = addressKey(record.address);
      if (key) schoolAddresses.set(key, schoolAddresses.has(key) ? null : record);
    }
    for (const item of found.values()) {
      if (known.some(record => record.categories.includes('plaque') && samePoint(record, item))) continue;
      const school = schoolAddresses.get(addressKey(item.address));
      if (school) {
        school.point ||= item.point;
        if (!school.categories.includes('plaque')) school.categories.push('plaque');
        school.sources = [...new Set([...(school.sources || []), ...item.sources])];
      } else {
        records.push(item);
      }
    }
    status.textContent = countParisPlaques() + ' plaques parisiennes · corpus et Paris Data';
    draw();
    renderSaved();
    if (location.hash.startsWith('#lieu-') && !selected) openChildHash();
  } catch {
    status.textContent = countParisPlaques() + ' plaques parisiennes de référence · inventaire partiel';
  }
})();
