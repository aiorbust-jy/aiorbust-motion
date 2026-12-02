// Aiorbust motion kit. Everything is a pure function of time, so renders are repeatable.
(() => {
  const fr = [];
  const $ = (s) => (typeof s === "string" ? document.querySelector(s) : s);
  const B = {
    tl: gsap.timeline({ paused: true }),
    onFrame: (f) => fr.push(f),
    // Title: one short rise and fade, then still. No typing, scrambling or falling letters.
    title: (sel, at) => B.tl.fromTo(sel, { y: 36, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, at),
    // Label or line of text: fade up.
    rise: (sel, at, y = 40) => B.tl.fromTo(sel, { y, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, at),
    // A number counting to its value: prices, credits, minutes.
    count(sel, from, to, at, d = 0.6, fmt = (v) => Math.round(v), ease = "power4.out") {
      const o = { v: from }; $(sel).textContent = fmt(from);
      B.tl.to(o, { v: to, duration: d, ease, onUpdate: () => ($(sel).textContent = fmt(o.v)) }, at);
    },
    // A progress track filling, the way the app shows a pod or a render coming up.
    fill: (sel, to, at, d = 0.9) => B.tl.fromTo(sel, { width: "0%" }, { width: to, duration: d, ease: "power3.inOut" }, at),
    // The ready moment: border turns green with two pulses, then settles. Once per scene, only when something is really ready.
    ready(sel, at) {
      B.tl.set(sel, { className: "+=on" }, at)
        .fromTo(sel, { boxShadow: "0 0 0 0 rgba(34,197,94,0)" }, { boxShadow: "0 0 0 10px rgba(34,197,94,0.35)", duration: 0.25, yoyo: true, repeat: 3 }, at);
    },
    logo: (el, size = 120) => ($(el).innerHTML = `<img src="logo.png" width="${size}" height="${size}"><span style="font-size:${size * 0.62}px">Aiorbust</span>`),
    done(dur) {
      const p = { t: 0 }, draw = () => fr.forEach((f) => f(p.t));
      B.tl.to(p, { t: dur, duration: dur, ease: "none", onUpdate: draw }, 0);
      window.__timelines = window.__timelines || {}; window.__timelines.main = B.tl; B.tl.seek(0); draw();
    },
  };
  window.B = B;
})();
