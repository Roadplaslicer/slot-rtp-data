/* Odds calculator: payout, implied probability, line margin and no-margin price.
   Plain JavaScript, no libraries. Works in the browser (window.OddsCalc) and in node (require). */
(function (root) {
  "use strict";

  function clean(text) {
    return String(text == null ? "" : text).trim().replace(/−/g, "-").replace(/,/g, ".").replace(/\s+/g, "");
  }

  // Returns decimal odds (total return per 1 staked) or an error string.
  function parseOdds(text, format) {
    var s = clean(text);
    if (s === "") return { ok: false, error: "Type the odds." };
    if (format === "fractional") {
      if (/^(evens|even|evs|ev)$/i.test(s)) return { ok: true, dec: 2 };
      var m = s.match(/^(\d+(?:\.\d+)?)[\/\-:](\d+(?:\.\d+)?)$/);
      if (!m) return { ok: false, error: "Fractional odds look like 5/2, 1/4 or evens." };
      var a = parseFloat(m[1]), b = parseFloat(m[2]);
      if (!(a > 0) || !(b > 0)) return { ok: false, error: "Both parts of fractional odds must be above 0." };
      return { ok: true, dec: 1 + a / b };
    }
    if (!/^[+-]?\d+(?:\.\d+)?$/.test(s)) return { ok: false, error: "Type a number." };
    var x = parseFloat(s);
    if (format === "american") {
      if (Math.abs(x) < 100) return { ok: false, error: "American odds are +100 or more, or -100 or less." };
      return { ok: true, dec: x > 0 ? 1 + x / 100 : 1 + 100 / Math.abs(x) };
    }
    if (!(x > 1)) return { ok: false, error: "Decimal odds must be above 1.00." };
    return { ok: true, dec: x };
  }

  function toAmerican(dec) {
    var n = dec - 1;
    return n >= 1 ? n * 100 : -100 / n;
  }

  // Best fraction a/b with b <= maxDen; exact flag says whether it equals dec - 1.
  function toFraction(dec, maxDen) {
    maxDen = maxDen || 100;
    var x = dec - 1, best = null;
    for (var b = 1; b <= maxDen; b++) {
      var a = Math.round(x * b);
      if (a < 1) continue;
      var err = Math.abs(a / b - x);
      if (!best || err < best.err - 1e-12) best = { a: a, b: b, err: err };
    }
    if (!best) return { a: 1, b: maxDen, exact: false };
    return { a: best.a, b: best.b, exact: best.err < 1e-9 };
  }

  // One bet: stake and odds -> profit, total return, implied probability, other formats.
  function single(oddsText, format, stakeText) {
    var p = parseOdds(oddsText, format);
    if (!p.ok) return p;
    var stake = parseFloat(clean(stakeText));
    if (clean(stakeText) === "") stake = 0;
    if (!(stake >= 0) || !isFinite(stake)) return { ok: false, error: "The stake must be a number of 0 or more." };
    var d = p.dec;
    return {
      ok: true,
      dec: d,
      american: toAmerican(d),
      fraction: toFraction(d),
      implied: 1 / d,
      stake: stake,
      profit: stake * (d - 1),
      payout: stake * d
    };
  }

  // A full line of 2 or 3 outcomes -> overround, margin, hold, no-margin (fair) prices.
  function market(oddsTexts, format) {
    var decs = [];
    for (var i = 0; i < oddsTexts.length; i++) {
      var p = parseOdds(oddsTexts[i], format);
      if (!p.ok) return { ok: false, error: "Outcome " + (i + 1) + ": " + p.error };
      decs.push(p.dec);
    }
    if (decs.length < 2) return { ok: false, error: "A line needs at least two outcomes." };
    var implied = decs.map(function (d) { return 1 / d; });
    var book = implied.reduce(function (s, v) { return s + v; }, 0);
    var fairP = implied.map(function (v) { return v / book; });
    return {
      ok: true,
      decs: decs,
      implied: implied,
      book: book,                 // sum of implied probabilities
      margin: book - 1,           // overround, quoted as the margin
      hold: 1 - 1 / book,         // share of a balanced handle the book keeps
      fairP: fairP,
      fairDec: fairP.map(function (q) { return 1 / q; }),
      fairAmerican: fairP.map(function (q) { return toAmerican(1 / q); })
    };
  }

  function fmtMoney(x) {
    return (Math.round(x * 100) / 100).toLocaleString("en-CA", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function fmtPct(x, dp) {
    return (x * 100).toFixed(dp == null ? 2 : dp) + "%";
  }
  function fmtDec(x) { return x.toFixed(x < 10 ? 3 : 2).replace(/0$/, ""); }
  function fmtAmerican(a) {
    var r = Math.round(a);
    if (Math.abs(a - r) > 0.05) r = Math.round(a * 10) / 10;
    return (r > 0 ? "+" : "") + r;
  }
  function fmtFrac(f) { return (f.exact ? "" : "≈ ") + f.a + "/" + f.b; }

  var api = { parseOdds: parseOdds, toAmerican: toAmerican, toFraction: toFraction, single: single, market: market,
    fmtMoney: fmtMoney, fmtPct: fmtPct, fmtDec: fmtDec, fmtAmerican: fmtAmerican, fmtFrac: fmtFrac };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.OddsCalc = api;
})(this);
