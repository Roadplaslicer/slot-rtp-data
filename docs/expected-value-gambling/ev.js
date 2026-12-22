/* Expected value calculator: pure functions, no libraries. */
(function (root) {
  "use strict";

  // Parse "1/37", "0.45", "45%" into a probability between 0 and 1.
  function parseProb(s) {
    s = String(s).trim().replace(",", ".");
    if (s === "") return NaN;
    if (/%$/.test(s)) return parseFloat(s) / 100;
    var m = s.match(/^(-?\d*\.?\d+)\s*\/\s*(\d*\.?\d+)$/);
    if (m) return parseFloat(m[1]) / parseFloat(m[2]);
    return /^-?\d*\.?\d+$/.test(s) ? parseFloat(s) : NaN;
  }

  function parseNum(s) {
    s = String(s).trim().replace(",", ".").replace(/^\+/, "");
    var m = s.match(/^(-?\d*\.?\d+)\s*\/\s*(\d*\.?\d+)$/);
    if (m) return parseFloat(m[1]) / parseFloat(m[2]);
    return /^-?\d*\.?\d+$/.test(s) ? parseFloat(s) : NaN;
  }

  // rows: [{p, net}] with net = result per 1 unit staked (loss is -1).
  function evaluate(rows) {
    var sum = 0, ev = 0, i;
    for (i = 0; i < rows.length; i++) {
      if (!(rows[i].p >= 0 && rows[i].p <= 1) || !isFinite(rows[i].net)) {
        return { error: "Row " + (i + 1) + " needs a probability between 0 and 1 and a numeric net result." };
      }
      sum += rows[i].p;
      ev += rows[i].p * rows[i].net;
    }
    if (Math.abs(sum - 1) > 1e-6) {
      return { error: "The probabilities add up to " + (sum * 100).toFixed(4) + "%, not 100%. Add the missing outcome (usually the loss) or fix a row." };
    }
    var v = 0;
    for (i = 0; i < rows.length; i++) v += rows[i].p * Math.pow(rows[i].net - ev, 2);
    return { ev: ev, variance: v, sd: Math.sqrt(v), edge: -ev, rtp: 1 + ev };
  }

  // A single bet at decimal odds d with win probability p.
  function oddsRows(p, d) {
    return [{ p: p, net: d - 1 }, { p: 1 - p, net: -1 }];
  }

  // Mean and standard deviation of the total after n independent bets of size stake.
  function session(res, stake, n) {
    return { mean: n * stake * res.ev, sd: Math.sqrt(n) * stake * res.sd };
  }

  var api = { parseProb: parseProb, parseNum: parseNum, evaluate: evaluate, oddsRows: oddsRows, session: session };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.EVCalc = api;
})(this);
