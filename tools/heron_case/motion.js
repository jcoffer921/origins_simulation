"use strict";
/* Small movements in place: heads and shoulders sink by one painted pixel, and hands move by one.
   No new pictures: pieces are cut out of the painted room, and the gap is filled from the empty one.

   How people move is never evidence. So this file is told only who is in the room and how long the
   page has been open. Everybody breathes and works at the same pace and by the same amount, all the
   time, and only the beginning is shifted, so that they do not move as one. */
const Motion = (() => {
  const BREATH = 3800, WORK = 1500;  // thousandths of a second, there and back
  // For each person: head and shoulders, then hands. Pixels of the room picture. `by` is how far.
  const PEOPLE = {
    imani: [
      { by: [0, 2], shapes: [[[614, 322], [617, 311], [627, 300], [635, 298], [642, 296], [650, 297], [659, 300], [666, 307], [669, 317], [677, 323],
        [683, 331], [685, 345], [687, 350], [685, 359], [681, 365], [678, 367], [683, 367], [694, 377], [700, 387], [704, 396],
        [614, 396], [618, 387], [624, 377], [633, 369], [644, 365], [642, 361], [641, 353], [629, 352], [620, 345], [616, 335]]] },
      { by: [2, 0], shapes: [[[646, 419], [656, 419], [661, 426], [660, 432], [652, 432], [646, 428]], [[676, 421], [684, 419], [686, 424], [683, 430], [676, 429]]] }],
    theo: [
      { by: [0, 2], shapes: [[[453, 232], [455, 223], [463, 215], [478, 213], [491, 214], [499, 220], [504, 229], [502, 239], [498, 241], [496, 249],
        [491, 260], [482, 261], [482, 262], [489, 266], [494, 272], [438, 272], [441, 263], [455, 255], [460, 252], [455, 247],
        [453, 238]]] },
      { by: [0, -2], shapes: [[[497, 276], [506, 275], [510, 280], [512, 285], [518, 290], [518, 300], [514, 306], [502, 312], [498, 308], [502, 298], [500, 290], [498, 288]]] }],
    nora: [
      { by: [0, 2], shapes: [[[1056, 480], [1056, 467], [1060, 460], [1067, 453], [1073, 448], [1081, 446], [1086, 447], [1085, 443], [1089, 437],
        [1097, 436], [1105, 437], [1110, 443], [1113, 450], [1112, 458], [1110, 460], [1113, 468], [1113, 477], [1107, 484],
        [1107, 486], [1116, 489], [1124, 495], [1125, 503], [1127, 508], [1085, 508], [1090, 501], [1091, 497], [1083, 499],
        [1073, 494], [1069, 489], [1060, 488]]] },
      { by: [0, -2], shapes: [[[1049, 530], [1050, 526], [1056, 524], [1062, 525], [1067, 530], [1066, 541], [1056, 541], [1051, 537]]] }],
    edith: [
      { by: [0, 2], shapes: [[[1390, 421], [1390, 414], [1391, 410], [1396, 407], [1396, 403], [1404, 400], [1417, 398], [1426, 402], [1426, 407],
        [1437, 408], [1446, 416], [1448, 423], [1448, 431], [1446, 436], [1449, 440], [1445, 446], [1442, 446], [1441, 451],
        [1433, 456], [1438, 466], [1443, 471], [1449, 478], [1383, 478], [1387, 468], [1392, 458], [1403, 450], [1411, 446],
        [1411, 442], [1404, 442], [1402, 429], [1396, 429]]] },
      { by: [2, 0], shapes: [[[1440, 494], [1450, 494], [1455, 502], [1456, 508], [1452, 510], [1444, 506], [1438, 500]]] }],
  };
  const order = Object.keys(PEOPLE);

  /* For everybody in the room: is the head down, and are the hands moved? 1 or 0 each. */
  function pose(there, now) {
    const half = (length, shift) => ((now / length + shift) % 1 >= 0.5 ? 1 : 0);
    return Object.fromEntries(there.filter(who => PEOPLE[who]).map(who => {
      const shift = order.indexOf(who) / order.length;
      return [who, [half(BREATH, shift * 0.9), half(WORK, shift * 0.8)]];
    }));
  }

  const outline = shapes => { const p = new Path2D(); for (const one of shapes) { one.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y)); p.closePath(); } return p; };

  /* Draw what has moved onto `b`, which shows `painted`. `empty` is the room without anybody. */
  function draw(b, painted, empty, poses) {
    for (const [who, parts] of Object.entries(poses)) PEOPLE[who].forEach(({ by: [dx, dy], shapes }, i) => {
      if (!parts[i]) return;
      const all = shapes.flat(), xs = all.map(p => p[0]), ys = all.map(p => p[1]);
      const x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, h = Math.max(...ys) - y, cut = outline(shapes);
      // Behind a hand the painting itself is right: the arm or what they work on
      if (i === 0) { b.save(); b.clip(cut); b.drawImage(empty, x, y, w, h, x, y, w, h); b.restore(); }
      b.save(); b.translate(dx, dy); b.clip(cut); b.drawImage(painted, x, y, w, h, x, y, w, h); b.restore();
    });
  }
  return { PEOPLE, pose, draw };
})();
