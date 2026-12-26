// House edge of any bet from its winning outcomes. Plain JS, no libraries.
(function (root) {
  "use strict";

  function num(s) {
    s = String(s).trim().replace("−", "-").replace(",", ".");
    var pct = /%$/.test(s);
    if (pct) s = s.slice(0, -1).trim();
    var m = s.match(/^(-?\d*\.?\d+)\s*\/\s*(\d*\.?\d+)$/);
    var x = m ? parseFloat(m[1]) / parseFloat(m[2]) : (/^-?\d*\.?\d+$/.test(s) ? parseFloat(s) : NaN);
    return pct ? x / 100 : x;
  }

  // rows: [{p, pay}], pay = "to 1" payout (0 = push, -0.5 = half the stake lost).
  // Whatever probability is left over loses the whole stake.
  function edge(rows) {
    var sum = 0, ev = 0, sq = 0, push = 0, i, p, x;
    for (i = 0; i < rows.length; i++) {
      p = rows[i].p; x = rows[i].pay;
      if (!(p >= 0 && p <= 1) || !isFinite(x) || x < -1) {
        return { error: "Row " + (i + 1) + " needs a probability from 0 to 1 and a payout of −1 or more." };
      }
      sum += p; ev += p * x; sq += p * x * x;
      if (x === 0) push += p;
    }
    if (sum > 1 + 1e-9) return { error: "The probabilities add up to " + (sum * 100).toFixed(2) + "%. They cannot pass 100%." };
    var lose = Math.max(0, 1 - sum);
    ev -= lose; sq += lose;
    return { edge: -ev, rtp: 1 + ev, lose: lose, push: push,
             settled: push < 1 ? -ev / (1 - push) : 0, sd: Math.sqrt(sq - ev * ev) };
  }

  // stake per round, number of rounds, average total put in per round (in base bets)
  function session(res, stake, rounds, avgBets) {
    return { loss: res.edge * stake * rounds, action: stake * rounds * avgBets,
             risk: res.edge / avgBets, sd: res.sd * stake * Math.sqrt(rounds) };
  }

  function simulate(rows, stake, rounds, sessions, rnd) {
    rnd = rnd || Math.random;
    var cum = [], c = 0, i, j, k, u, t, out = [], ahead = 0;
    for (i = 0; i < rows.length; i++) { c += rows[i].p; cum.push(c); }
    for (i = 0; i < sessions; i++) {
      t = 0;
      for (j = 0; j < rounds; j++) {
        u = rnd();
        for (k = 0; k < cum.length && u >= cum[k]; k++);
        t += k < cum.length ? rows[k].pay : -1;
      }
      if (t > 1e-9) ahead++;
      out.push(t * stake);
    }
    out.sort(function (a, b) { return a - b; });
    return { low: out[Math.floor(sessions * 0.05)], high: out[Math.floor(sessions * 0.95)], ahead: ahead / sessions };
  }

  var api = { num: num, edge: edge, session: session, simulate: simulate };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.HouseEdge = api;
})(this);
