/* Blackjack bet spread calculator. No network, no dependencies.
   Data: Hi-Lo simulation on the bjsim engine, 6 decks, S17, DAS, no surrender,
   blackjack 3:2, dealer peeks, basic strategy only, no index plays, no insurance,
   every round played. For each true count bucket (TC = floor(running count /
   decks left), clipped to -6..+8): cnt = rounds, s1 = sum of net result per
   1-unit bet, s2 = sum of squared net results.
   "rng" = 200,000,000 rounds with the shoe reshuffled before every round.
   For a ramp b(TC): average bet = sum(b*cnt)/R, EV per round mu = sum(b*s1)/R,
   variance = sum(b^2*s2)/R - mu^2 (rounds treated as independent).
   Risk of ruin (lifetime) = exp(-2*mu*B/var); within n rounds a Brownian
   motion approximation with drift mu and variance var per round.
*/
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.SpreadCalc = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  var DATA = {"0.75":{"lo":-6,"cnt":[5433474,4304373,7909005,13659108,25158513,38376868,53914800,23888879,13142058,7447917,4239656,2402915,1309169,718834,762193],"s1":[-232229.0,-119432.0,-173767.5,-217157.0,-282837.0,-244321.0,-97046.0,95500.0,112481.5,96243.0,72572.0,51049.5,33128.0,20643.5,26417.0],"s2":[7740969.0,5988086.0,10889072.75,18622497.0,33941394.0,51338714.0,71527973.5,31353508.5,17083281.75,9589008.0,5410082.0,3039597.25,1641678.5,896261.25,933625.0]},"0.83":{"lo":-6,"cnt":[7974545,4948125,8397190,13883743,24194327,36302921,51711903,22961357,13414379,7876224,4921928,2966663,1850453,1115449,1730060],"s1":[-350644.0,-136509.5,-181572.0,-221232.0,-267499.5,-222399.0,-88906.5,86448.0,115652.0,109543.0,84312.0,66774.0,48673.5,33535.5,65876.0],"s2":[11401197.0,6879283.25,11562017.5,18924579.0,32654870.75,48551082.5,68561236.25,30123265.0,17425258.0,10137608.0,6279388.0,3753128.5,2321612.75,1387667.75,2115354.0]},"rng":{"rounds":200000000,"s1":-804201.5,"s2":266324403.25}};

  function phi(x) { // standard normal CDF, Abramowitz-Stegun 7.1.26 via erf
    var z = Math.abs(x) / Math.SQRT2, t = 1 / (1 + 0.3275911 * z);
    var y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-z * z);
    return x >= 0 ? 0.5 * (1 + y) : 0.5 * (1 - y);
  }

  // ramp: array of units for TC <=+1, +2, +3, +4, +5, >=+6
  function betFor(ramp, tc) {
    if (tc <= 1) return ramp[0];
    if (tc >= 6) return ramp[5];
    return ramp[tc - 1];
  }

  function stats(ramp, game) {
    var mu, varr, avg;
    if (game === "rng") {
      var r = DATA.rng, b = ramp[0];
      avg = b;
      mu = b * r.s1 / r.rounds;
      varr = b * b * r.s2 / r.rounds - mu * mu;
    } else {
      var d = DATA[game], R = 0, sb = 0, sm = 0, sv = 0;
      for (var i = 0; i < d.cnt.length; i++) {
        var u = betFor(ramp, d.lo + i);
        R += d.cnt[i]; sb += u * d.cnt[i]; sm += u * d.s1[i]; sv += u * u * d.s2[i];
      }
      avg = sb / R; mu = sm / R; varr = sv / R - mu * mu;
    }
    return { avgBet: avg, mu: mu, sd: Math.sqrt(varr), edge: mu / avg, spread: Math.max.apply(null, ramp) / Math.min.apply(null, ramp) };
  }

  function ruin(s, bank, n) {
    var v = s.sd * s.sd;
    var life = s.mu > 0 ? Math.exp(-2 * s.mu * bank / v) : 1;
    if (!n) return life;
    var q = Math.sqrt(v * n);
    var a = phi((-bank - s.mu * n) / q);
    var e = -2 * s.mu * bank / v;
    var bterm = e > 700 ? Infinity : Math.exp(e) * phi((-bank + s.mu * n) / q);
    return Math.min(1, a + (isFinite(bterm) ? bterm : 0));
  }

  function behind(s, n) { return phi(-s.mu * n / (s.sd * Math.sqrt(n))); }

  return { stats: stats, ruin: ruin, behind: behind, betFor: betFor, phi: phi, DATA: DATA };
});
