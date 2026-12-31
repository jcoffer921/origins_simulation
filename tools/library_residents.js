/* Draws everyone with one routine, on the page of the library trial. See library_residents.py. */
async given => {
  const { Figures, SHEETS, dated } = await import("/library/figures.js"), BIG = trial.room.figure, UP = 16, WAY = { front: 0, back: 1, left: 2, right: 3 };
  const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
  const bitmap = (data, type) => createImageBitmap(new Blob([Uint8Array.from(atob(data), z => z.charCodeAt(0))], { type }));
  const figures = new Figures(await Promise.all(SHEETS.map(name => fetch(`/library/art/${name}.webp`).then(r => r.blob()).then(createImageBitmap)))), large = (way, put, by) => figures.cell(put, WAY[way], 0, by);
  /* Everybody, from the back of the room to the front. Each is cut where something stands in front of them. */
  function room(people) {
    const c = canvas(trial.room.width, trial.room.height), s = c.getContext("2d"); s.drawImage(trial.picture, 0, 0);
    for (const { x, y, way, put } of [...people].sort((a, b) => a.y - b.y)) {
      const one = canvas(c.width, c.height), q = one.getContext("2d"), art = large(way, put, BIG);
      q.fillStyle = "#00000055"; q.beginPath(); q.ellipse(x, y - 4, 20 * BIG, 6 * BIG, 0, 0, 7); q.fill();
      q.drawImage(art, x - 40 * BIG, y - (116 + UP) * BIG);
      q.globalCompositeOperation = "destination-out";
      for (const t of trial.things) if (trial.behind(t.name, x, y)) { const m = canvas(t.w, t.h), o = m.getContext("2d"), d = o.createImageData(t.w, t.h); d.data.set(t.solid); o.putImageData(d, 0, 0); q.drawImage(m, t.x, t.y); }
      s.drawImage(one, 0, 0);
    }
    return c;
  }

  trial.paused = true; const [px, py] = given.player; trial.place(px, py); trial.settle(); trial.compose();
  const me = { x: px, y: py, way: "back" }, mine = room([me]).getContext("2d").getImageData(0, 0, trial.room.width, trial.room.height).data;
  const theirs = trial.scene.getContext("2d").getImageData(0, 0, trial.room.width, trial.room.height).data; let differs = 0;
  for (let i = 0; i < mine.length; i++) if (Math.abs(mine[i] - theirs[i]) > 1) differs++;

  const faces = await Promise.all(given.people.map(one => bitmap(one.portrait, "image/png")));
  const words = (q, text, x, y, size, color, wide = 0) => {
    q.font = `${size}px Georgia, serif`; q.fillStyle = color; q.textBaseline = "alphabetic"; let line = "";
    for (const word of text.split(" ")) { if (wide && line && q.measureText(`${line} ${word}`).width > wide) { q.fillText(line, x, y); y += size * 1.3; line = word; } else line = line ? `${line} ${word}` : word; }
    q.fillText(line, x, y); return y + size * 1.3;
  };
  function card(q, n, x, y, wide) {  // portrait, figure, name, age and work
    const one = given.people[n]; q.fillStyle = "#141c3a"; q.fillRect(x, y, wide, 300); q.strokeStyle = "#c9a54a"; q.lineWidth = 2; q.strokeRect(x + 1, y + 1, wide - 2, 298);
    q.fillStyle = "#e9d3ae"; q.fillRect(x + 14, y + 14, 192, 192); q.fillRect(x + 214, y + 14, 180, 272); q.imageSmoothingEnabled = false;
    q.drawImage(faces[n], x + 14, y + 14, 192, 192); q.drawImage(large("front", one.outfit, 2), x + 224, y + 14);
    const next = words(q, `${one.name}, ${one.age}`, x + 14, y + 230, 18, "#f3e6c8", 194); words(q, one.does, x + 14, next, 14, "#c8c3da", 194);
  }

  const stands = given.places.map(([x, y, way], n) => ({ x, y, way, put: given.people[n].outfit }));
  const scene = room([...stands, { ...me, way: "front" }]), all = canvas(1672, 941 + 324), q = all.getContext("2d");
  q.fillStyle = "#02061a"; q.fillRect(0, 0, all.width, all.height); q.drawImage(scene, 0, 0);
  q.drawImage(trial.picture, 1425, 100, 235, 84, 1425, 14, 235, 84);  // no painted time: the simulation has none. Copied from the night below it
  q.fillStyle = "#070b22"; q.fillRect(130, 72, 180, 32); q.textAlign = "center"; words(q, given.date, 213, 95, 25, "#f3e6c8"); q.textAlign = "left";
  words(q, "EXAMPLE", 1560, 925, 20, "#f0d264");
  given.places.forEach((_, n) => card(q, n, 10 + n * 414, 953, 410));
  const twelve = canvas(1672, 3 * 312 + 12), t = twelve.getContext("2d"); t.fillStyle = "#02061a"; t.fillRect(0, 0, twelve.width, twelve.height);
  given.people.slice(0, 12).forEach((_, n) => card(t, n, 10 + n % 4 * 414, 12 + Math.floor(n / 4) * 312, 410));
  return { "player differs": differs, "closed places": [...given.places, given.player].filter(([x, y]) => !trial.floor.open(x, y)).map(([x, y]) => [x, y]), "left over": figures.left, pictures: { library: all.toDataURL("image/png"), twelve: twelve.toDataURL("image/png") } };
}
