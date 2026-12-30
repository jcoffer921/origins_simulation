"use strict";
/* The music: a slow piece for a felt piano, strings and bass, played by the browser itself, so there is
   no recording to load and nothing to license. It never hears about the game, so it can give nothing
   away. M or the button turns it off and on, and the browser remembers. */
(() => {
  const button = document.getElementById("music"), Audio = window.AudioContext;
  if (!Audio) { button.hidden = true; return; }
  const BEAT = 60 / 63, BAR = 4 * BEAT, LOUD = 0.8, KEY = "heron-music";

  /* Two halves of eight bars. Each bar: the bass, the chord, and the tune as [beat, note, beats].
     Notes are numbered as on a MIDI keyboard: 60 is middle C. */
  const FIRST = [
    [38, [57, 60, 64, 65], [[0, 69, 2], [2, 72, 1], [3, 76, 1]]],
    [34, [58, 62, 65, 69], [[0, 74, 3]]],
    [41, [57, 60, 64, 67], [[0, 72, 1.5], [1.5, 69, .5], [2, 67, 2]]],
    [36, [55, 60, 64, 69], [[1, 64, 1], [2, 67, 2]]],
    [43, [58, 62, 65, 69], [[0, 70, 2], [2, 69, 1], [3, 65, 1]]],
    [38, [57, 60, 62, 65], [[0, 69, 3]]],
    [34, [58, 62, 65, 69], [[0, 65, 1], [1, 67, 1], [2, 62, 2]]],
    [33, [57, 61, 64, 67], [[1, 64, 3]]]];
  const SECOND = [
    [41, [57, 60, 64, 67], [[0, 76, 2], [2, 72, 2]]],
    [36, [55, 60, 64, 67], [[0, 74, 1], [1, 72, 1], [2, 67, 2]]],
    [43, [58, 62, 65, 69], [[0, 70, 1.5], [1.5, 72, .5], [2, 74, 2]]],
    [38, [57, 60, 65, 69], [[0, 69, 3]]],
    [34, [58, 62, 65, 69], [[1, 65, 1], [2, 69, 1], [3, 74, 1]]],
    [33, [57, 60, 65, 69], [[0, 72, 3]]],
    [43, [55, 58, 62, 65], [[0, 70, 1], [1, 69, 1], [2, 67, 2]]],
    [33, [57, 62, 64, 69], [[0, 64, 4]]]];
  // The second time the tune rests, so that two minutes pass before anything comes back.
  const BARS = [...FIRST, ...FIRST.map(([bass, chord]) => [bass, chord, []]), ...SECOND, ...FIRST];
  const pitch = note => 440 * 2 ** ((note - 69) / 12);

  /* The room it is heard in: everything goes through `out`, and part of it echoes. */
  function hall(sound) {
    const out = sound.createGain(), echo = sound.createConvolver(), some = sound.createGain();
    const size = Math.round(sound.sampleRate * 2.6), tail = sound.createBuffer(2, size, sound.sampleRate);
    for (let side = 0; side < 2; side++) {
      const d = tail.getChannelData(side);
      for (let i = 0; i < size; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / size) ** 3;
    }
    echo.buffer = tail; some.gain.value = 0.35;
    out.connect(sound.destination); out.connect(some); some.connect(echo); echo.connect(sound.destination);
    return out;
  }

  function tone(sound, out, wave, note, at, long, loud, rise, dull, apart = 0) {
    const from = sound.createOscillator(), soft = sound.createBiquadFilter(), gain = sound.createGain();
    from.type = wave; from.frequency.value = pitch(note); from.detune.value = apart;
    soft.type = "lowpass"; soft.frequency.value = dull;
    gain.gain.setValueAtTime(0, at);
    gain.gain.linearRampToValueAtTime(loud, at + rise);
    if (rise < 0.1) gain.gain.exponentialRampToValueAtTime(0.0001, at + long);  // struck: it dies away
    else { gain.gain.setValueAtTime(loud, at + long - rise); gain.gain.linearRampToValueAtTime(0, at + long); }
    from.connect(soft); soft.connect(gain); gain.connect(out);
    from.start(at); from.stop(at + long + 0.05);
    from.onended = () => gain.disconnect();
  }

  function piano(sound, out, note, at, long, loud) {
    tone(sound, out, "triangle", note, at, long, loud, 0.012, 1500);
    tone(sound, out, "sine", note + 12, at, long * 0.5, loud * 0.2, 0.008, 3000);
  }

  function bar(sound, out, which, at) {
    const [bass, chord, tune] = BARS[which % BARS.length];
    tone(sound, out, "sine", bass, at, BAR * 1.1, 0.16, 0.06, 400);
    for (const note of chord) for (const apart of [-5, 5]) tone(sound, out, "triangle", note, at, BAR + 1.2, 0.016, 1.2, 700, apart);
    [0, 1, 2, 3, 2, 1].forEach((n, i) => piano(sound, out, chord[n], at + (i + 1) * BEAT / 2 + Math.random() * 0.02, 2.2, 0.035 + Math.random() * 0.012));
    for (const [beat, note, beats] of tune) piano(sound, out, note, at + beat * BEAT + Math.random() * 0.015, beats * BEAT + 1.6, 0.13);
  }

  /* --- Playing it --- */

  let sound = null, main, next = 0, count = 0, wait = 0, on = true;
  try { on = localStorage.getItem(KEY) !== "off"; } catch { /* the browser keeps nothing: it starts on */ }

  function ahead() {
    if (sound.state !== "running") return;
    if (next < sound.currentTime) next = sound.currentTime + 0.1;
    while (next < sound.currentTime + 3) { bar(sound, main, count++, next); next += BAR; }
  }

  /* Browsers allow sound only after a key or a click, so this is tried at each one until it plays. */
  function wake() {
    if (!on || document.hidden) return;
    if (!sound) {
      sound = new Audio(); main = hall(sound); main.gain.value = 0;
      sound.onstatechange = ahead;
      setInterval(ahead, 500);
    }
    clearTimeout(wait);
    if (sound.state !== "running") sound.resume().catch(() => {});
    fade(LOUD, 0.6);
  }
  function rest() {
    if (!sound) return;
    fade(0, 0.12);
    clearTimeout(wait); wait = setTimeout(() => sound.suspend(), 700);
  }
  function fade(to, slow) {
    main.gain.cancelScheduledValues(sound.currentTime);
    main.gain.setTargetAtTime(to, sound.currentTime, slow);
  }
  function label() {
    button.lastElementChild.textContent = on ? "Music on" : "Music off";
  }
  function turn() {
    on = !on; label();
    try { localStorage.setItem(KEY, on ? "on" : "off"); } catch { /* not remembered */ }
    if (on) wake(); else rest();
  }

  label();
  const first = () => { if (!sound || sound.state !== "running") wake(); };
  addEventListener("pointerup", first);
  addEventListener("keydown", event => {
    if (event.code !== "KeyM" || event.ctrlKey || event.altKey || event.metaKey) first();
    else if (!event.repeat) turn();
  });
  button.onclick = () => { turn(); document.getElementById("room").focus(); };
  document.addEventListener("visibilitychange", () => document.hidden ? rest() : wake());

  window.Music = { hall, bar, BAR, BARS, LOUD, playing: () => Boolean(sound) && sound.state === "running" };  // for checking it
})();
