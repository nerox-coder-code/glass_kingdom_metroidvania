(() => {
  "use strict";

  const W = 960;
  const H = 540;
  const canvas = document.querySelector("#game");
  const ctx = canvas.getContext("2d");
  const saveKey = "abime-de-verre-browser-save-v1";
  const colors = {
    ink: "#0a0d1a", white: "#ecf4ff", muted: "#93a4be",
    cyan: "#5fe7e8", blue: "#4f87ff", violet: "#af77ff",
    gold: "#ffd270", red: "#ff697e", green: "#78e8a4",
  };
  const themes = {
    sanctuary: ["#0e1b30", "#1f4153", "#3fb1b2"],
    gallery: ["#15132b", "#382b4c", "#a477d0"],
    archives: ["#0d1731", "#233a61", "#69b2f4"],
    forge: ["#23141d", "#55282a", "#ff855b"],
    garden: ["#0c2326", "#204e46", "#73efb2"],
    bridge: ["#0f152b", "#2d3e60", "#6fb7ff"],
    abyss: ["#090a1d", "#2b1c48", "#b573ff"],
    heart: ["#230c21", "#5e193e", "#ff709f"],
  };
  const rooms = {
    sanctuaire: {
      name: "Le Sanctuaire noyé", theme: "sanctuary",
      doors: { E: ["galerie"], N: ["jardin", "DASH"], W: ["profondeurs_00"] },
      platforms: [[110, 405, 180, 18], [360, 330, 150, 18], [650, 400, 190, 18]],
      pickups: [["s1", "shard", 420, 280], ["s2", "shard", 700, 350]],
      shrine: [180, 450], enemies: [],
    },
    galerie: {
      name: "La Galerie fendue", theme: "gallery",
      doors: { W: ["sanctuaire"], E: ["forge", "DASH"], N: ["archives"] },
      platforms: [[100, 420, 170, 18], [330, 355, 160, 18], [590, 300, 170, 18], [760, 420, 100, 18]],
      hazards: [[390, 484, 160, 16]], enemies: [["crawler", 520, 480, 450, 690, "g1"], ["wisp", 760, 240, 690, 850, "g2"]],
      pickups: [["g1", "shard", 190, 375], ["g2", "relic", 675, 255]],
    },
    archives: {
      name: "Les Archives astrales", theme: "archives",
      doors: { S: ["galerie"], E: ["passerelle", "DOUBLE"] },
      platforms: [[65, 420, 150, 18], [280, 360, 145, 18], [510, 300, 150, 18], [735, 385, 160, 18]],
      hazards: [[280, 484, 170, 16]], enemies: [["wisp", 300, 260, 220, 430, "a1"], ["crawler", 690, 480, 620, 830, "a2"]],
      pickups: [["dash", "DASH", 480, 250], ["a1", "shard", 820, 345]],
      breakables: [[875, 300, 42, 88]],
    },
    forge: {
      name: "La Forge silencieuse", theme: "forge",
      doors: { W: ["galerie"], N: ["passerelle", "DOUBLE"] },
      platforms: [[90, 420, 150, 18], [330, 365, 150, 18], [575, 305, 160, 18], [760, 420, 120, 18]],
      hazards: [[300, 484, 170, 16], [615, 484, 120, 16]], enemies: [["crawler", 480, 480, 400, 560, "f1"], ["turret", 760, 250, 710, 850, "f2"]],
      pickups: [["double", "DOUBLE", 490, 255], ["f1", "shard", 185, 380]], shrine: [145, 450],
    },
    jardin: {
      name: "Le Jardin de verre", theme: "garden",
      doors: { S: ["sanctuaire", "DASH"], E: ["archives"] },
      platforms: [[70, 420, 175, 18], [310, 350, 140, 18], [560, 285, 170, 18], [765, 420, 130, 18]],
      hazards: [[420, 484, 130, 16]], enemies: [["wisp", 255, 255, 180, 350, "j1"], ["wisp", 690, 210, 600, 820, "j2"]],
      pickups: [["bolt", "BOLT", 485, 230], ["j1", "shard", 815, 365], ["j2", "relic", 130, 380]],
    },
    passerelle: {
      name: "La Passerelle brisée", theme: "bridge",
      doors: { W: ["archives", "DOUBLE"], S: ["forge", "DOUBLE"], E: ["abime"] },
      platforms: [[80, 420, 130, 18], [270, 350, 140, 18], [500, 290, 150, 18], [745, 365, 130, 18]],
      hazards: [[215, 484, 400, 16]], enemies: [["crawler", 650, 480, 590, 760, "p1"], ["wisp", 390, 205, 320, 470, "p2"]],
      pickups: [["p1", "shard", 340, 310], ["p2", "shard", 820, 325]],
    },
    abime: {
      name: "L'Abîme suspendu", theme: "abyss",
      doors: { W: ["passerelle"], N: ["coeur", "BOLT"] },
      platforms: [[60, 420, 160, 18], [300, 355, 150, 18], [550, 300, 150, 18], [770, 410, 125, 18]],
      hazards: [[220, 484, 320, 16], [700, 484, 150, 16]], enemies: [["turret", 330, 245, 280, 400, "b1"], ["wisp", 720, 205, 650, 830, "b2"]],
      pickups: [["b1", "relic", 625, 260], ["b2", "shard", 820, 365]],
    },
    coeur: {
      name: "Le Cœur du prisme", theme: "heart",
      doors: { S: ["abime", "BOLT"] },
      platforms: [[0, 500, 385, 40], [575, 500, 385, 40], [250, 390, 115, 16], [600, 390, 115, 16]],
      pickups: [["c1", "shard", 170, 455]], boss: true,
    },
  };

  const regionNames = [
    "Les Mines englouties", "La Sylve luminescente", "Les Fours oubliés",
    "La Bibliothèque inversée", "Les Failles du firmament", "Le Royaume sans aube",
  ];
  const extraNames = [
    ["Galerie des mineurs", "Puits des lanternes", "Rails brisés", "Dortoir noyé", "Citerne ancienne", "Veine de cristal", "Salle des foreuses", "Ascenseur effondré"],
    ["Lisière chantante", "Serre oubliée", "Marais de verre", "Nid des lucioles", "Bosquet inversé", "Racines profondes", "Étang suspendu", "Cœur des spores"],
    ["Atelier désert", "Conduits brûlants", "Fonderie rouge", "Réserve de charbon", "Moteur central", "Galerie des chaînes", "Four colossal", "Chambre des scories"],
    ["Rayonnage infini", "Salle des cartes", "Scriptorium", "Observatoire", "Archives scellées", "Escalier mouvant", "Salle des astres", "Index interdit"],
    ["Pont des exilés", "Tour foudroyée", "Balcons du vide", "Nef suspendue", "Précipice bleu", "Clocher brisé", "Passage des vents", "Porte céleste"],
    ["Plaines cendrées", "Temple éteint", "Canyon noir", "Prison du prisme", "Jardin de cendres", "Palais fracturé", "Antichambre du néant", "Dernier seuil"],
  ];
  const themeNames = ["gallery", "garden", "forge", "archives", "bridge", "abyss"];
  for (let i = 0; i < 48; i += 1) {
    const region = Math.floor(i / 8);
    const local = i % 8;
    const id = `profondeurs_${String(i).padStart(2, "0")}`;
    const previous = i === 0 ? "sanctuaire" : `profondeurs_${String(i - 1).padStart(2, "0")}`;
    const next = i === 47 ? "sanctuaire" : `profondeurs_${String(i + 1).padStart(2, "0")}`;
    rooms[id] = {
      name: `${regionNames[region]} · ${extraNames[region][local]}`,
      theme: themeNames[region],
      doors: { W: [previous], E: [next] },
      platforms: [[70, 420, 145, 18], [275, 335 + (local % 3) * 18, 145, 18], [500, 285 + (local % 2) * 35, 145, 18], [735, 410, 150, 18]],
      hazards: local === 0 || local === 4 ? [] : [[410, 484, 135 + (local % 3) * 25, 16]],
      enemies: [[["crawler", "wisp", "turret"][(i + region) % 3], 470, (i + region) % 3 === 0 ? 470 : 250, 390, 610, `e${i}a`]],
      pickups: [[`extra${i}a`, "shard", 180, 375], [`extra${i}b`, "shard", 790, 355]],
      shrine: local === 0 || local === 4 ? [115, 450] : null,
      boss: local === 7,
    };
  }

  const held = new Set();
  const pressed = new Set();
  const abilities = new Set();
  const collected = new Set();
  const killed = new Set();
  const discovered = new Set(["sanctuaire"]);
  const player = {
    x: 170, y: 458, w: 28, h: 42, vx: 0, vy: 0, facing: 1,
    health: 5, maxHealth: 5, mana: 3, maxMana: 3, grounded: false,
    invulnerable: 0, dashTime: 0, dashCooldown: 0, attackCooldown: 0,
    attackTime: 0, attackHits: new Set(), jumps: 0,
  };
  let roomId = "sanctuaire";
  let state = "menu";
  let shards = 0;
  let relics = 0;
  let toast = "";
  let toastTimer = 0;
  let bossHp = 24;
  const boss = { x: 690, y: 418, shot: 1.1, charge: 3.2, charging: 0, direction: -1, flash: 0 };
  let bossDefeated = false;
  let roomEnemies = [];
  let projectiles = [];
  let particles = [];
  let roomPickups = [];
  let lastFrame = 0;
  let lastSave = "";

  const room = () => rooms[roomId];
  const rects = () => {
    const floor = room().doors.S
      ? [[0, H - 40, 420, 40], [540, H - 40, W - 540, 40]]
      : [[0, H - 40, W, 40]];
    return floor.concat(room().platforms || []);
  };
  const intersects = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
  const box = (x, y, w, h) => ({ x, y, w, h });

  function say(message, seconds = 2) {
    toast = message;
    toastTimer = seconds;
  }

  function save() {
    const data = {
      roomId, x: player.x, y: player.y, health: player.health, maxHealth: player.maxHealth,
      mana: player.mana, abilities: [...abilities], collected: [...collected],
      killed: [...killed], discovered: [...discovered], shards, relics, bossDefeated,
    };
    try {
      const serialized = JSON.stringify(data);
      if (serialized !== lastSave) {
        localStorage.setItem(saveKey, serialized);
        lastSave = serialized;
      }
    } catch (error) {
      console.warn("La sauvegarde locale n'est pas disponible.", error);
    }
  }

  function load() {
    try {
      const data = JSON.parse(localStorage.getItem(saveKey) || "null");
      if (!data || !rooms[data.roomId]) return false;
      roomId = data.roomId;
      player.x = Number.isFinite(data.x) ? data.x : 170;
      player.y = Number.isFinite(data.y) ? data.y : 458;
      player.maxHealth = Math.max(5, Math.min(8, data.maxHealth || 5));
      player.health = Math.max(1, Math.min(player.maxHealth, data.health || 5));
      player.mana = Math.max(0, Math.min(4, data.mana || 0));
      player.maxMana = 3;
      abilities.clear(); (data.abilities || []).forEach((value) => abilities.add(value));
      collected.clear(); (data.collected || []).forEach((value) => collected.add(value));
      killed.clear(); (data.killed || []).forEach((value) => killed.add(value));
      discovered.clear(); (data.discovered || ["sanctuaire"]).forEach((value) => discovered.add(value));
      discovered.add(roomId);
      shards = data.shards || 0;
      relics = data.relics || 0;
      bossDefeated = Boolean(data.bossDefeated);
      lastSave = JSON.stringify(data);
      return true;
    } catch (error) {
      console.warn("La sauvegarde est illisible; une nouvelle partie sera créée.", error);
      return false;
    }
  }

  function loadRoom() {
    discovered.add(roomId);
    roomEnemies = (room().enemies || []).filter((entry) => !killed.has(entry[5])).map((entry) => ({
      kind: entry[0], x: entry[1], y: entry[2], left: entry[3], right: entry[4],
      id: entry[5], hp: entry[0] === "crawler" ? 2 : 3, direction: -1, timer: Math.random() * 4,
      shot: 1.5 + Math.random(),
    }));
    roomPickups = (room().pickups || []).filter((entry) => !collected.has(entry[0]) && !abilities.has(entry[1]))
      .map((entry) => ({ id: entry[0], kind: entry[1], x: entry[2], y: entry[3], phase: Math.random() * 6 }));
    projectiles = [];
  }

  function newGame() {
    roomId = "sanctuaire";
    player.x = 170; player.y = 458; player.vx = 0; player.vy = 0;
    player.health = player.maxHealth = 5; player.mana = player.maxMana = 3;
    player.invulnerable = 0; player.dashTime = 0; player.dashCooldown = 0;
    player.attackTime = 0; player.attackCooldown = 0; player.attackHits.clear();
    player.grounded = false; player.jumps = 0;
    abilities.clear(); collected.clear(); killed.clear(); discovered.clear();
    discovered.add(roomId);
    shards = 0; relics = 0; bossDefeated = false; bossHp = 24;
    boss.x = 690; boss.y = 418; boss.shot = 1.1; boss.charge = 3.2;
    boss.charging = 0; boss.direction = -1; boss.flash = 0;
    loadRoom();
    state = "playing";
    save();
  }

  function platforms() {
    const values = rects().map(([x, y, w, h]) => box(x, y, w, h));
    if (room().breakables && !collected.has(`wall:${roomId}`)) {
      for (const [x, y, w, h] of room().breakables) values.push(box(x, y, w, h));
    }
    return values;
  }

  function spawnParticles(x, y, color, count = 10) {
    for (let i = 0; i < count; i += 1) {
      const angle = Math.random() * Math.PI * 2;
      const speed = 40 + Math.random() * 180;
      particles.push({ x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, life: .35 + Math.random() * .4, color });
    }
  }

  function hurt(amount) {
    if (player.invulnerable > 0 || player.dashTime > 0) return;
    player.health -= amount;
    player.invulnerable = 1.1;
    player.vy = -320;
    player.vx = -player.facing * 180;
    if (player.health <= 0) {
      player.health = player.maxHealth;
      player.mana = player.maxMana;
      roomId = "sanctuaire"; player.x = 170; player.y = 458;
      say("Tu reprends ton souffle au Sanctuaire.", 2.5);
      loadRoom();
      save();
    } else {
      say("Touché !");
    }
  }

  function transition(direction) {
    const door = room().doors[direction];
    if (!door) return false;
    if (door[1] && !abilities.has(door[1])) {
      say(`Passage scellé · capacité requise : ${door[1]}`);
      if (direction === "E") player.x = W - player.w - 2;
      if (direction === "W") player.x = 2;
      if (direction === "N") { player.y = 2; player.vy = 0; }
      if (direction === "S") { player.y = H - player.h - 42; player.vy = 0; }
      return false;
    }
    roomId = door[0];
    loadRoom();
    if (direction === "E") { player.x = 24; player.y = Math.max(90, Math.min(420, player.y)); }
    if (direction === "W") { player.x = W - player.w - 24; player.y = Math.max(90, Math.min(420, player.y)); }
    if (direction === "N") { player.x = 625; player.y = H - 96; }
    if (direction === "S") { player.x = W / 2; player.y = 75; }
    player.vx = 0; player.vy = 0; player.invulnerable = .6;
    say(room().name, 1.8);
    save();
    return true;
  }

  function attack() {
    player.attackTime = .2;
    player.attackCooldown = .32;
    player.attackHits.clear();
  }

  function damageBoss(amount) {
    if (bossDefeated) return;
    bossHp = Math.max(0, bossHp - amount);
    boss.flash = .16;
    spawnParticles(boss.x, boss.y - 20, colors.red, 8);
    if (bossHp === 0) {
      bossDefeated = true;
      shards += 5;
      say("Le Gardien du prisme est vaincu !", 4);
      state = "victory";
      save();
    }
  }

  function updateBoss(dt) {
    if (!room().boss || bossDefeated) return;
    boss.flash = Math.max(0, boss.flash - dt);
    const targetX = player.x + player.w / 2;
    if (boss.charging > 0) {
      boss.charging -= dt;
      boss.x += boss.direction * 390 * dt;
      if (boss.x < 430 || boss.x > 835) {
        boss.x = Math.max(430, Math.min(835, boss.x));
        boss.direction *= -1;
        boss.charging = 0;
      }
    } else {
      boss.x += Math.sin(performance.now() * .0008) * 28 * dt;
      boss.shot -= dt;
      boss.charge -= dt;
      if (boss.shot <= 0) {
        const dx = targetX - boss.x;
        const dy = player.y + player.h / 2 - (boss.y - 24);
        const length = Math.max(1, Math.hypot(dx, dy));
        projectiles.push({ x: boss.x, y: boss.y - 25, vx: dx / length * 285, vy: dy / length * 285, friendly: false, life: 4 });
        boss.shot = 1.45;
      }
      if (boss.charge <= 0) {
        boss.direction = targetX > boss.x ? 1 : -1;
        boss.charging = .62;
        boss.charge = 3.7;
        say("Le Gardien prépare une charge !", 1.2);
      }
    }
    if (intersects(box(player.x, player.y, player.w, player.h), box(boss.x - 48, boss.y - 62, 96, 124))) hurt(1);
  }

  function hitEnemy(enemy, damage) {
    enemy.hp -= damage;
    spawnParticles(enemy.x, enemy.y, colors.cyan, 8);
    if (enemy.hp <= 0) {
      enemy.dead = true;
      killed.add(enemy.id);
      if (Math.random() < .55) player.mana = Math.min(player.maxMana, player.mana + 1);
      say("Créature dissipée.", 1.2);
      save();
    }
  }

  function castBolt() {
    if (!abilities.has("BOLT")) { say("Tu n'as pas encore l'Éclat astral."); return; }
    if (player.mana <= 0) { say("Énergie insuffisante."); return; }
    player.mana -= 1;
    projectiles.push({ x: player.x + player.w / 2, y: player.y + 18, vx: player.facing * 470, vy: 0, friendly: true, life: 1.4 });
  }

  function interact() {
    if (room().shrine && Math.hypot(player.x + player.w / 2 - room().shrine[0], player.y + player.h / 2 - room().shrine[1]) < 88) {
      player.health = player.maxHealth; player.mana = player.maxMana;
      say("Autel activé · santé et énergie restaurées.");
      save();
      return;
    }
    say("Rien à activer ici.", 1);
  }

  function update(dt) {
    toastTimer = Math.max(0, toastTimer - dt);
    if (state !== "playing") return;
    const left = held.has("ArrowLeft") || held.has("KeyA") || held.has("KeyQ");
    const right = held.has("ArrowRight") || held.has("KeyD");
    const direction = left === right ? 0 : (left ? -1 : 1);
    if (direction) player.facing = direction;
    player.vx = direction * 270;
    player.invulnerable = Math.max(0, player.invulnerable - dt);
    player.dashCooldown = Math.max(0, player.dashCooldown - dt);
    player.attackCooldown = Math.max(0, player.attackCooldown - dt);
    player.attackTime = Math.max(0, player.attackTime - dt);
    player.dashTime = Math.max(0, player.dashTime - dt);

    if (pressed.has("Space") || pressed.has("ArrowUp") || pressed.has("KeyW") || pressed.has("KeyZ")) {
      const maxJumps = abilities.has("DOUBLE") ? 2 : 1;
      if (player.grounded || player.jumps < maxJumps) {
        player.vy = player.jumps === 0 ? -630 : -575;
        player.grounded = false;
        player.jumps += 1;
      }
    }
    if ((pressed.has("ShiftLeft") || pressed.has("ShiftRight") || pressed.has("KeyX")) && abilities.has("DASH") && player.dashCooldown <= 0) {
      player.dashTime = .17;
      player.dashCooldown = .65;
    }
    if ((pressed.has("KeyJ") || pressed.has("KeyC")) && player.attackCooldown <= 0) attack();
    if (pressed.has("KeyF") || pressed.has("KeyO")) castBolt();
    if (pressed.has("KeyE")) interact();
    if (player.dashTime > 0) player.vx = player.facing * 650;
    player.x += player.vx * dt;
    let body = box(player.x, player.y, player.w, player.h);
    for (const p of platforms()) {
      if (intersects(body, p)) {
        if (player.vx > 0) player.x = p.x - player.w;
        else if (player.vx < 0) player.x = p.x + p.w;
        body.x = player.x;
      }
    }

    const oldBottom = player.y + player.h;
    player.vy = Math.min(920, player.vy + 1650 * dt);
    player.y += player.vy * dt;
    player.grounded = false;
    body = box(player.x, player.y, player.w, player.h);
    for (const p of platforms()) {
      if (!intersects(body, p)) continue;
      if (player.vy >= 0 && oldBottom <= p.y + 10) {
        player.y = p.y - player.h; player.vy = 0; player.grounded = true; player.jumps = 0;
      } else if (player.vy < 0) {
        player.y = p.y + p.h; player.vy = 0;
      }
      body.y = player.y;
    }
    if (player.x + player.w < 0) transition("W");
    else if (player.x > W) transition("E");
    else if (player.y + player.h < 0) transition("N");
    else if (player.y > H) transition("S");

    for (const [x, y, w, h] of room().hazards || []) {
      if (intersects(box(player.x, player.y, player.w, player.h), box(x, y, w, h))) hurt(1);
    }
    for (const enemy of roomEnemies) {
      if (enemy.dead) continue;
      enemy.timer += dt;
      if (enemy.kind === "crawler") {
        enemy.x += enemy.direction * 80 * dt;
        if (enemy.x < enemy.left || enemy.x > enemy.right) enemy.direction *= -1;
        enemy.x = Math.max(enemy.left, Math.min(enemy.right, enemy.x));
      } else if (enemy.kind === "wisp") {
        enemy.x += enemy.direction * 50 * dt;
        if (enemy.x < enemy.left || enemy.x > enemy.right) enemy.direction *= -1;
        enemy.y += Math.sin(enemy.timer * 2.4) * 28 * dt;
      } else {
        enemy.shot -= dt;
        if (enemy.shot <= 0 && Math.abs(player.x - enemy.x) < 520) {
          const dx = player.x + player.w / 2 - enemy.x;
          const dy = player.y + player.h / 2 - enemy.y;
          const length = Math.max(1, Math.hypot(dx, dy));
          projectiles.push({ x: enemy.x, y: enemy.y, vx: dx / length * 230, vy: dy / length * 230, friendly: false, life: 3 });
          enemy.shot = 2.2;
        }
      }
      if (intersects(box(player.x, player.y, player.w, player.h), box(enemy.x - 18, enemy.y - 18, 36, 36))) hurt(1);
    }
    updateBoss(dt);
    if (player.attackTime > 0) {
      const range = box(player.facing > 0 ? player.x + player.w - 2 : player.x - 52, player.y + 3, 54, player.h - 6);
      for (const enemy of roomEnemies) {
        if (!enemy.dead && !player.attackHits.has(enemy.id) && intersects(range, box(enemy.x - 22, enemy.y - 24, 44, 48))) {
          player.attackHits.add(enemy.id);
          hitEnemy(enemy, 1);
        }
      }
      if (room().boss && !bossDefeated && !player.attackHits.has("boss")
        && intersects(range, box(boss.x - 48, boss.y - 62, 96, 124))) {
        player.attackHits.add("boss");
        damageBoss(1);
      }
    }
    for (const pickup of roomPickups) pickup.phase += dt;
    for (const pickup of [...roomPickups]) {
      if (!intersects(box(player.x, player.y, player.w, player.h), box(pickup.x - 16, pickup.y - 18, 32, 36))) continue;
      collected.add(pickup.id);
      roomPickups.splice(roomPickups.indexOf(pickup), 1);
      if (pickup.kind === "shard") { shards += 1; say("Éclat de verre récupéré.", 1.2); }
      else if (pickup.kind === "relic") { relics += 1; say("Relique ancienne découverte !", 1.8); }
      else if (pickup.kind === "heart") { player.maxHealth = Math.min(8, player.maxHealth + 1); player.health = player.maxHealth; }
      else {
        abilities.add(pickup.kind);
        say(`Nouvelle capacité : ${pickup.kind}`, 2.2);
      }
      spawnParticles(pickup.x, pickup.y, pickup.kind === "relic" ? colors.gold : colors.cyan, 15);
      save();
    }
    for (const projectile of [...projectiles]) {
      projectile.x += projectile.vx * dt; projectile.y += projectile.vy * dt; projectile.life -= dt;
      const pbox = box(projectile.x - 7, projectile.y - 7, 14, 14);
      let remove = projectile.life <= 0 || projectile.x < -30 || projectile.x > W + 30 || projectile.y < -30 || projectile.y > H + 30;
      if (!remove && platforms().some((p) => intersects(pbox, p))) remove = true;
      if (!remove && projectile.friendly) {
        const enemy = roomEnemies.find((e) => !e.dead && intersects(pbox, box(e.x - 20, e.y - 20, 40, 40)));
        if (enemy) { hitEnemy(enemy, 2); remove = true; }
        if (!remove && room().boss && !bossDefeated && intersects(pbox, box(boss.x - 48, boss.y - 62, 96, 124))) {
          damageBoss(2); remove = true;
        }
      } else if (!remove && intersects(pbox, box(player.x, player.y, player.w, player.h))) { hurt(1); remove = true; }
      if (remove) projectiles.splice(projectiles.indexOf(projectile), 1);
    }
    for (const particle of particles) {
      particle.life -= dt; particle.x += particle.vx * dt; particle.y += particle.vy * dt;
      particle.vy += 120 * dt;
    }
    particles = particles.filter((particle) => particle.life > 0);

    if (pressed.has("Escape")) state = "pause";
    else if (pressed.has("KeyM")) state = "map";
    else if (pressed.has("KeyI")) state = "inventory";
    save();
  }

  function roundRect(x, y, w, h, r, fill, stroke = null) {
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
    ctx.fillStyle = fill; ctx.fill();
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1; ctx.stroke(); }
  }

  function glow(x, y, radius, color, alpha = .3) {
    const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius);
    gradient.addColorStop(0, color);
    gradient.addColorStop(1, "transparent");
    ctx.globalAlpha = alpha;
    ctx.fillStyle = gradient;
    ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
    ctx.globalAlpha = 1;
  }

  function text(value, x, y, size = 16, color = colors.white, align = "left", weight = 500) {
    ctx.font = `${weight} ${size}px system-ui, sans-serif`;
    ctx.textAlign = align;
    ctx.textBaseline = "middle";
    ctx.fillStyle = color;
    ctx.fillText(value, x, y);
  }

  function drawBackground() {
    const theme = themes[room().theme] || themes.sanctuary;
    const gradient = ctx.createLinearGradient(0, 0, 0, H);
    gradient.addColorStop(0, theme[0]); gradient.addColorStop(1, colors.ink);
    ctx.fillStyle = gradient; ctx.fillRect(0, 0, W, H);
    glow(220, 170, 180, theme[2], .09);
    glow(760, 340, 220, theme[2], .08);
    for (let i = 0; i < 12; i += 1) {
      const x = ((i * 97 + 23) % W);
      const base = 438 + Math.sin(i * 2.1) * 24;
      const height = 55 + ((i * 43) % 120);
      ctx.fillStyle = i % 2 ? "rgba(35, 91, 116, .16)" : "rgba(87, 78, 134, .13)";
      ctx.beginPath();
      ctx.moveTo(x - 24, base); ctx.lineTo(x - 5, base - height * .7);
      ctx.lineTo(x + 2, base - height); ctx.lineTo(x + 14, base - height * .35);
      ctx.lineTo(x + 31, base); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = "rgba(170, 231, 244, .15)";
      ctx.beginPath(); ctx.moveTo(x + 2, base - height + 8); ctx.lineTo(x + 7, base - 4); ctx.stroke();
    }
    for (let i = 0; i < 55; i += 1) {
      const x = (i * 193 + 61) % W;
      const y = (i * 97 + 31) % 445;
      ctx.globalAlpha = .25 + ((i % 5) * .1);
      ctx.fillStyle = "#d9faff";
      ctx.fillRect(x, y, i % 4 === 0 ? 2 : 1, i % 4 === 0 ? 2 : 1);
    }
    ctx.globalAlpha = 1;
    ctx.fillStyle = "rgba(3, 7, 19, .45)";
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(110, 0); ctx.lineTo(0, 145); ctx.fill();
    ctx.beginPath(); ctx.moveTo(W, 0); ctx.lineTo(W - 130, 0); ctx.lineTo(W, 170); ctx.fill();
  }

  function drawWorld() {
    drawBackground();
    for (const { x, y, w, h } of platforms()) {
      ctx.fillStyle = y >= H - 40 ? "#111a2b" : "#1a243a";
      ctx.fillRect(x, y, w, h);
      ctx.fillStyle = themes[room().theme][2];
      ctx.globalAlpha = .75; ctx.fillRect(x, y, w, 3); ctx.globalAlpha = 1;
      ctx.fillStyle = "rgba(174, 218, 238, .16)";
      for (let px = x + 12; px < x + w; px += 42) ctx.fillRect(px, y + 7, 20, 2);
    }
    for (const [x, y, w, h] of room().hazards || []) {
      ctx.fillStyle = "#34182e"; ctx.fillRect(x, y, w, h);
      ctx.fillStyle = colors.red;
      for (let px = x; px < x + w; px += 18) {
        ctx.beginPath(); ctx.moveTo(px, y + 6); ctx.lineTo(px + 9, y - 9); ctx.lineTo(px + 18, y + 6); ctx.fill();
      }
    }
    drawDoors();
    if (room().shrine) {
      const [x, y] = room().shrine;
      glow(x, y - 20, 38, colors.cyan, .35);
      ctx.fillStyle = "#376d86";
      ctx.beginPath(); ctx.moveTo(x - 24, y); ctx.lineTo(x - 14, y - 36); ctx.lineTo(x, y - 46); ctx.lineTo(x + 14, y - 36); ctx.lineTo(x + 24, y); ctx.fill();
      ctx.fillStyle = colors.cyan;
      ctx.beginPath(); ctx.moveTo(x, y - 39); ctx.lineTo(x + 8, y - 22); ctx.lineTo(x, y - 8); ctx.lineTo(x - 8, y - 22); ctx.fill();
      text("E", x, y - 58, 12, colors.white, "center", 700);
    }
    if (room().breakables && !collected.has(`wall:${roomId}`)) {
      for (const [x, y, w, h] of room().breakables) {
        roundRect(x, y, w, h, 5, "#273149", "#718cad");
        ctx.strokeStyle = "#a0c0d9"; ctx.beginPath(); ctx.moveTo(x + 7, y + 10); ctx.lineTo(x + w - 7, y + h - 10); ctx.stroke();
      }
    }
    for (const pickup of roomPickups) {
      const y = pickup.y + Math.sin(pickup.phase * 2) * 5;
      const color = pickup.kind === "relic" ? colors.gold : (pickup.kind === "DASH" ? colors.cyan : colors.violet);
      glow(pickup.x, y, 25, color, .3);
      ctx.fillStyle = color;
      ctx.beginPath(); ctx.moveTo(pickup.x, y - 15); ctx.lineTo(pickup.x + 11, y); ctx.lineTo(pickup.x, y + 15); ctx.lineTo(pickup.x - 11, y); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = "#f4ffff"; ctx.lineWidth = 1; ctx.stroke();
    }
    for (const enemy of roomEnemies) if (!enemy.dead) drawEnemy(enemy);
    if (room().boss && !bossDefeated) drawBoss();
    for (const projectile of projectiles) {
      const color = projectile.friendly ? colors.violet : colors.red;
      glow(projectile.x, projectile.y, 18, color, .5);
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(projectile.x, projectile.y, 7, 0, Math.PI * 2); ctx.fill();
    }
    drawPlayer();
    drawHud();
    if (toastTimer > 0 && toast) {
      roundRect(190, 65, 580, 42, 11, "rgba(8, 13, 28, .9)", "rgba(116, 177, 208, .6)");
      text(toast, W / 2, 86, 15, colors.white, "center", 650);
    }
  }

  function drawDoors() {
    const doorColor = themes[room().theme][2];
    for (const side of Object.keys(room().doors)) {
      const door = room().doors[side];
      const locked = door[1] && !abilities.has(door[1]);
      ctx.fillStyle = locked ? "#29263b" : "rgba(52, 117, 153, .4)";
      ctx.strokeStyle = locked ? "#82718f" : doorColor;
      ctx.lineWidth = 2;
      if (side === "E" || side === "W") {
        const x = side === "E" ? W - 15 : 0;
        roundRect(x, 385, 15, 110, 7, ctx.fillStyle, ctx.strokeStyle);
      } else {
        const x = 420, y = side === "N" ? 0 : H - 15;
        roundRect(x, y, 120, 15, 7, ctx.fillStyle, ctx.strokeStyle);
      }
      if (locked) text("×", side === "E" ? W - 32 : side === "W" ? 32 : W / 2, side === "N" ? 30 : side === "S" ? H - 30 : 440, 18, colors.white, "center", 700);
    }
  }

  function drawEnemy(enemy) {
    const color = enemy.kind === "turret" ? colors.gold : enemy.kind === "wisp" ? colors.violet : "#5ad5bc";
    glow(enemy.x, enemy.y, 31, color, .3);
    if (enemy.kind === "crawler") {
      ctx.fillStyle = "#182139"; ctx.beginPath(); ctx.ellipse(enemy.x, enemy.y + 2, 20, 14, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = color; ctx.beginPath(); ctx.ellipse(enemy.x, enemy.y - 3, 17, 12, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#182139"; ctx.fillRect(enemy.x - 8, enemy.y - 5, 4, 4); ctx.fillRect(enemy.x + 5, enemy.y - 5, 4, 4);
    } else if (enemy.kind === "wisp") {
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(enemy.x, enemy.y, 15, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#1c1c36"; ctx.beginPath(); ctx.arc(enemy.x - 5, enemy.y, 2.5, 0, Math.PI * 2); ctx.arc(enemy.x + 5, enemy.y, 2.5, 0, Math.PI * 2); ctx.fill();
    } else {
      roundRect(enemy.x - 20, enemy.y - 22, 40, 44, 8, "#2f2333", color);
      ctx.fillStyle = color; ctx.beginPath(); ctx.arc(enemy.x, enemy.y - 4, 6, 0, Math.PI * 2); ctx.fill();
    }
  }

  function drawBoss() {
    const { x, y } = boss;
    glow(x, y - 22, 74, "#ad5185", .35);
    ctx.fillStyle = boss.flash > 0 ? colors.white : "#ad5185";
    ctx.beginPath(); ctx.ellipse(x, y, 42, 58, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x - 30, y - 20); ctx.lineTo(x - 56, y - 65); ctx.lineTo(x - 8, y - 38); ctx.lineTo(x, y - 82); ctx.lineTo(x + 12, y - 38); ctx.lineTo(x + 56, y - 65); ctx.lineTo(x + 30, y - 20); ctx.fill();
    ctx.fillStyle = "#ffd1df"; ctx.beginPath(); ctx.arc(x, y - 15, 16, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#280e2b"; ctx.fillRect(x - 7, y - 17, 4, 5); ctx.fillRect(x + 4, y - 17, 4, 5);
  }

  function drawPlayer() {
    const x = player.x, y = player.y;
    if (player.invulnerable > 0 && Math.floor(player.invulnerable * 12) % 2) return;
    glow(x + player.w / 2, y + player.h / 2, 32, colors.cyan, .2);
    const bob = player.grounded ? Math.sin(performance.now() * .012) * (Math.abs(player.vx) > 10 ? 2 : .6) : 0;
    ctx.fillStyle = "rgba(4, 9, 22, .45)";
    ctx.beginPath(); ctx.ellipse(x + player.w / 2, y + player.h + 1, 16, 4, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#1a2a48";
    ctx.beginPath(); ctx.moveTo(x + 6, y + 18 + bob); ctx.lineTo(x - 1, y + 39 + bob);
    ctx.lineTo(x + 8, y + 36 + bob); ctx.lineTo(x + 14, y + 42 + bob);
    ctx.lineTo(x + 24, y + 38 + bob); ctx.lineTo(x + 22, y + 17 + bob); ctx.closePath(); ctx.fill();
    roundRect(x + 5, y + 13 + bob, player.w - 10, player.h - 16, 7, "#344b72", "#80d9e8");
    ctx.fillStyle = "#efd6bc"; ctx.beginPath(); ctx.arc(x + player.w / 2, y + 10 + bob, 9, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#263653";
    ctx.beginPath(); ctx.moveTo(x + 5, y + 10 + bob); ctx.lineTo(x + 10, y + 1 + bob);
    ctx.lineTo(x + 19, y + 3 + bob); ctx.lineTo(x + 24, y + 11 + bob); ctx.lineTo(x + 18, y + 8 + bob);
    ctx.lineTo(x + 10, y + 8 + bob); ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#142139"; ctx.fillRect(x + (player.facing > 0 ? 17 : 8), y + 8 + bob, 3, 3);
    ctx.fillStyle = "#66cbd8";
    ctx.fillRect(x + 5, y + 34 + bob, 8, 7); ctx.fillRect(x + 16, y + 34 + bob, 8, 7);
    ctx.fillStyle = "#182740";
    ctx.fillRect(x + 4, y + 40 + bob, 10, 3); ctx.fillRect(x + 15, y + 40 + bob, 10, 3);
    if (player.attackTime > 0) {
      ctx.strokeStyle = "rgba(160, 246, 255, .28)"; ctx.lineWidth = 11;
      ctx.beginPath();
      ctx.arc(x + player.w / 2 + player.facing * 24, y + 21, 28, player.facing > 0 ? -1 : 2, player.facing > 0 ? 1 : 4);
      ctx.stroke();
      ctx.strokeStyle = "rgba(220, 255, 255, .95)"; ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(x + player.w / 2 + player.facing * 24, y + 21, 28, player.facing > 0 ? -1 : 2, player.facing > 0 ? 1 : 4);
      ctx.stroke();
    }
  }

  function drawHud() {
    for (let i = 0; i < player.maxHealth; i += 1) {
      ctx.fillStyle = i < player.health ? colors.red : "#493041";
      ctx.beginPath(); ctx.arc(30 + i * 23, 28, 8, 0, Math.PI * 2); ctx.fill();
    }
    text("ÉNERGIE", 18, 52, 10, colors.muted, "left", 700);
    for (let i = 0; i < player.maxMana; i += 1) {
      ctx.fillStyle = i < player.mana ? colors.violet : "#36364f";
      ctx.beginPath(); ctx.arc(91 + i * 17, 53, 5, 0, Math.PI * 2); ctx.fill();
    }
    text(room().name, W - 18, 22, 17, colors.white, "right", 700);
    text(`◇ ${shards}    ✧ ${relics}/16`, W - 18, 47, 13, colors.gold, "right");
    text("M : carte · I : carnet · Échap : pause", W / 2, 19, 11, "#a9b9cf", "center");
    if (room().boss && !bossDefeated) {
      roundRect(330, 78, 300, 12, 6, "#261723");
      roundRect(332, 80, 296 * Math.max(0, bossHp / 24), 8, 4, colors.red);
      text("LE GARDIEN DU PRISME", W / 2, 63, 12, colors.white, "center", 700);
    }
  }

  function drawOverlay(title, lines) {
    ctx.fillStyle = "rgba(3, 6, 18, .8)"; ctx.fillRect(0, 0, W, H);
    roundRect(180, 115, 600, 310, 18, "rgba(9, 15, 32, .97)", "rgba(115, 180, 205, .8)");
    text(title, W / 2, 160, 27, colors.white, "center", 700);
    lines.forEach((line, index) => text(line, W / 2, 215 + index * 36, 15, index === lines.length - 1 ? colors.cyan : colors.muted, "center"));
    text("Appuie sur Échap, M ou I pour revenir", W / 2, 385, 12, colors.muted, "center");
  }

  function drawMap() {
    drawWorld();
    const visible = [...discovered].filter((id) => rooms[id]);
    drawOverlay("CARTE DES PROFONDEURS", [
      `${visible.length} salles découvertes sur ${Object.keys(rooms).length}`,
      `Position : ${room().name}`,
      `Pouvoirs : ${[...abilities].join(" · ") || "aucun"}`,
      "Les salles visitées sont sauvegardées.",
    ]);
  }

  function drawInventory() {
    drawWorld();
    drawOverlay("CARNET DU VOYAGEUR", [
      `Éclats : ${shards}    Reliques : ${relics}/16`,
      `Pouvoirs : ${[...abilities].join(" · ") || "aucun"}`,
      `Santé : ${player.health}/${player.maxHealth}    Énergie : ${player.mana}/${player.maxMana}`,
      `Salles explorées : ${discovered.size}/${Object.keys(rooms).length}`,
    ]);
  }

  function drawMenu() {
    drawBackground();
    for (let i = 0; i < 10; i += 1) {
      const x = 50 + i * 96;
      const peak = 90 + Math.sin(performance.now() * .001 + i) * 35;
      ctx.fillStyle = "#1c4058";
      ctx.beginPath(); ctx.moveTo(x, 455); ctx.lineTo(x + 30, 455 - peak); ctx.lineTo(x + 52, 455); ctx.fill();
    }
    glow(W / 2, 155, 110, colors.cyan, .24);
    ctx.fillStyle = "#5fd1dc"; ctx.beginPath(); ctx.moveTo(480, 70); ctx.lineTo(545, 155); ctx.lineTo(480, 240); ctx.lineTo(415, 155); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = "#d8ffff"; ctx.lineWidth = 2; ctx.stroke();
    text("L'ABÎME", W / 2, 290, 49, colors.white, "center", 750);
    text("DE VERRE", W / 2, 337, 30, colors.cyan, "center", 750);
    text("Un metroidvania d'exploration, de lumière et de mystère", W / 2, 377, 15, colors.muted, "center");
    roundRect(335, 410, 290, 44, 11, "rgba(16, 36, 56, .95)", "rgba(98, 216, 226, .8)");
    text("ENTRÉE · NOUVELLE PARTIE / CONTINUER", W / 2, 432, 14, colors.white, "center", 700);
    text("Aucune installation : le jeu tourne dans ton navigateur.", W / 2, 488, 13, colors.muted, "center");
  }

  function draw() {
    if (state === "menu") drawMenu();
    else if (state === "map") drawMap();
    else if (state === "inventory") drawInventory();
    else {
      drawWorld();
      if (state === "pause") drawOverlay("PAUSE", ["Échap pour reprendre", "M pour la carte · I pour le carnet"]);
      if (state === "victory") drawOverlay("LE PRISME EST LIBÉRÉ", ["La lumière revient dans les profondeurs.", "Entrée pour continuer l'exploration", `Reliques : ${relics}/16 · Salles explorées : ${discovered.size}/${Object.keys(rooms).length}`]);
    }
  }

  function frame(time) {
    const dt = Math.min((time - lastFrame) / 1000 || 0, .035);
    lastFrame = time;
    update(dt);
    draw();
    pressed.clear();
    requestAnimationFrame(frame);
  }

  window.addEventListener("keydown", (event) => {
    if (["Space", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(event.code)) event.preventDefault();
    if (!held.has(event.code)) pressed.add(event.code);
    held.add(event.code);
    if (state === "menu" && (event.code === "Enter" || event.code === "NumpadEnter")) {
      if (!load()) newGame();
      else { loadRoom(); state = "playing"; say("Sauvegarde chargée.", 1.5); }
    } else if (state === "victory" && (event.code === "Enter" || event.code === "NumpadEnter")) {
      state = "playing";
    } else if (state === "pause" && event.code === "Escape") {
      state = "playing";
    } else if (state === "map" && event.code === "KeyM") {
      state = "playing";
    } else if (state === "inventory" && event.code === "KeyI") {
      state = "playing";
    }
  });
  window.addEventListener("keyup", (event) => held.delete(event.code));
  window.addEventListener("blur", () => held.clear());
  canvas.addEventListener("pointerdown", () => {
    canvas.focus();
    if (state === "menu") {
      if (!load()) newGame();
      else { loadRoom(); state = "playing"; }
    }
  });
  window.addEventListener("beforeunload", save);
  loadRoom();
  requestAnimationFrame(frame);
})();
