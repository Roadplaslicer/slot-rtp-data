/* Kelly fraction for one win-or-lose bet. No network, no dependencies.
   Win probability: a percent such as 55 or 55%, or a fraction such as 18/37.
   Odds: decimal (2, 1.909), American (+150, -110) or fractional (3/2, evens).
   Net odds b = decimal odds - 1. f* = (b*p - q) / b. If that is not positive, the stake is 0.
   Arithmetic is done in exact fractions; only the log growth is a float.
*/
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.KellyCalc = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  function gcd(a, b) {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b) {
      var t = a % b;
      a = b;
      b = t;
    }
    return a || 1;
  }

  function norm(n, d) {
    if (d < 0) {
      n = -n;
      d = -d;
    }
    if (d === 0 || !Number.isSafeInteger(n) || !Number.isSafeInteger(d)) return null;
    var g = gcd(n, d);
    return { n: n / g, d: d / g };
  }

  function parseUnsigned(text) {
    var s = String(text).trim().replace(/,/g, "");
    if (!/^\d+(\.\d+)?$/.test(s)) return null;
    if (s.replace(".", "").length > 12) return null;
    var parts = s.split(".");
    var frac = parts[1] || "";
    var den = Math.pow(10, frac.length);
    var num = Number(parts[0]) * den + (frac === "" ? 0 : Number(frac));
    return norm(num, den);
  }

  function parseRatio(s) {
    var m = String(s).trim().match(/^(\d+)\s*\/\s*(\d+)$/);
    return m ? norm(Number(m[1]), Number(m[2])) : null;
  }

  function parseProb(text) {
    var s = String(text).trim().replace(/%$/, "").trim();
    var r = parseRatio(s);
    if (r) return r;
    var dec = parseUnsigned(s);
    if (!dec) return null;
    return norm(dec.n, dec.d * 100);
  }

  var ONE = { n: 1, d: 1 };
  function add(a, b) { return norm(a.n * b.d + b.n * a.d, a.d * b.d); }
  function sub(a, b) { return norm(a.n * b.d - b.n * a.d, a.d * b.d); }
  function mul(a, b) { return norm(a.n * b.n, a.d * b.d); }
  function div(a, b) { return norm(a.n * b.d, a.d * b.n); }
  function cmp(a, b) { return a.n * b.d - b.n * a.d; }
  function val(a) { return a.n / a.d; }

  // Returns decimal odds k as a fraction, or null.
  function parseOdds(text, format) {
    var s = String(text).trim();
    if (format === "american") {
      var m = s.match(/^([+-]?)(\d+(?:\.\d+)?)$/);
      if (!m) return null;
      var a = parseUnsigned(m[2]);
      if (!a || cmp(a, norm(100, 1)) < 0) return null;
      if (m[1] === "-") return add(ONE, div(norm(100, 1), a));
      return add(ONE, div(a, norm(100, 1)));
    }
    if (format === "fractional") {
      if (/^(evens|even|evs)$/i.test(s)) return norm(2, 1);
      var r = parseRatio(s);
      if (!r || r.n === 0) return null;
      return add(ONE, r);
    }
    return parseUnsigned(s);
  }

  function parseMult(text) {
    if (text === "1") return norm(1, 1);
    if (text === "1/2") return norm(1, 2);
    if (text === "1/4") return norm(1, 4);
    return null;
  }

  // Expected change in ln(wealth) for one bet of fraction f, in nats.
  function growth(p, b, f) {
    var pf = val(p), bf = val(b), ff = val(f);
    if (ff === 0) return 0;
    return pf * Math.log(1 + bf * ff) + (1 - pf) * Math.log(1 - ff);
  }

  function compute(probText, oddsText, bankText, multText, format) {
    format = format || "decimal";
    var p = parseProb(probText);
    if (!p) {
      return { ok: false, error: "Type the win probability as a percent such as 55, or as a fraction such as 18/37." };
    }
    var k = parseOdds(oddsText, format);
    if (!k) {
      var hint = {
        decimal: "Decimal odds look like 2 or 1.91.",
        american: "American odds look like +150 or -110 (at least 100 either way).",
        fractional: "Fractional odds look like 3/2, 10/11 or evens."
      }[format] || "Check the odds.";
      return { ok: false, error: hint };
    }
    var mult = parseMult(multText);
    if (!mult) return { ok: false, error: "Choose full, half or quarter Kelly." };

    var bank = null;
    var bankTrim = String(bankText == null ? "" : bankText).trim();
    if (bankTrim !== "") {
      bank = parseUnsigned(bankTrim);
      if (!bank) return { ok: false, error: "The bankroll has to be a positive number, such as 1000." };
    }
    if (!(p.n > 0 && cmp(p, ONE) < 0)) {
      return { ok: false, error: "The win probability has to be above 0% and below 100%." };
    }
    if (cmp(k, ONE) <= 0) {
      return { ok: false, error: "Decimal odds have to be above 1, otherwise a win pays nothing." };
    }

    var b = sub(k, ONE);
    var q = sub(ONE, p);
    var edge = sub(mul(k, p), ONE);      // expected profit per 1 staked = b*p - q
    var fStar = div(edge, b);
    var implied = div(ONE, k);
    var applied = edge.n > 0 ? mul(fStar, mult) : norm(0, 1);
    var units = bank ? mul(bank, applied) : null;

    return {
      ok: true,
      p: p, q: q, b: b, k: k,
      edge: edge,
      fStar: fStar,
      implied: implied,
      mult: mult,
      applied: applied,
      units: units,
      bank: bank,
      growth: growth(p, b, applied)
    };
  }

  function fmtPct(fr, places) {
    var sign = fr.n < 0 ? "−" : "";
    var v = (Math.abs(fr.n) / fr.d) * 100;
    var s = v.toFixed(places == null ? 2 : places).replace(/0+$/, "").replace(/\.$/, "");
    return sign + s + "%";
  }

  function fmtFrac(fr) {
    var sign = fr.n < 0 ? "−" : "";
    var n = Math.abs(fr.n);
    if (fr.d === 1) return sign + String(n);
    return sign + n + "/" + fr.d;
  }

  function fmtNum(fr, places) {
    if (!fr) return "—";
    var sign = fr.n < 0 ? "−" : "";
    var v = Math.abs(fr.n) / fr.d;
    if (Math.abs(v - Math.round(v)) < 1e-9) return sign + String(Math.round(v));
    return sign + v.toFixed(places == null ? 2 : places).replace(/0+$/, "").replace(/\.$/, "");
  }

  return {
    compute: compute,
    growth: growth,
    parseOdds: parseOdds,
    fmtPct: fmtPct,
    fmtFrac: fmtFrac,
    fmtNum: fmtNum
  };
});
