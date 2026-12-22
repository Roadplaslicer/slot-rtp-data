/* Malmuth-Harville ICM: exact finishing probabilities and prize equity.
   Stacks and payouts are plain numbers. No dependencies. */
(function (root) {
  function placeProbs(stacks) {
    var n = stacks.length, memo = {};
    function go(mask) {
      if (memo[mask]) return memo[mask];
      var ids = [], total = 0, i;
      for (i = 0; i < n; i++) if (mask & (1 << i)) { ids.push(i); total += stacks[i]; }
      var m = ids.length, P = [];
      for (i = 0; i < n; i++) P.push(new Array(m).fill(0));
      if (total <= 0) return (memo[mask] = P);
      ids.forEach(function (k) {
        var pk = stacks[k] / total;
        if (pk === 0) return;
        P[k][0] += pk;
        if (m > 1) {
          var sub = go(mask & ~(1 << k));
          ids.forEach(function (j) {
            if (j === k) return;
            for (var t = 0; t < m - 1; t++) P[j][t + 1] += pk * sub[j][t];
          });
        }
      });
      return (memo[mask] = P);
    }
    return go((1 << n) - 1);
  }
  function equity(stacks, payouts) {
    var P = placeProbs(stacks);
    return stacks.map(function (s, i) {
      var e = 0;
      for (var p = 0; p < payouts.length && p < stacks.length; p++) e += P[i][p] * payouts[p];
      return e;
    });
  }
  /* All-in between a and b, everybody else folds. Effective stack moves. */
  function bubbleFactor(stacks, payouts, a, b) {
    var eff = Math.min(stacks[a], stacks[b]);
    var now = equity(stacks, payouts)[a];
    var win = stacks.slice(); win[a] += eff; win[b] -= eff;
    var lose = stacks.slice(); lose[a] -= eff; lose[b] += eff;
    function eqOf(arr) {
      var keep = [], idx = -1;
      arr.forEach(function (x, i) { if (x > 0) { if (i === a) idx = keep.length; keep.push(x); } });
      return idx < 0 ? null : equity(keep, payouts)[idx];
    }
    var eW = eqOf(win), eL = eqOf(lose);
    /* a player who busts takes the prize for the place they finish in */
    if (eL === null) {
      var left = lose.filter(function (x) { return x > 0; }).length;
      eL = payouts[left] || 0;
    }
    var g = eW - now, l = now - eL;
    return { now: now, ifWin: eW, ifLose: eL, gain: g, loss: l, bf: l / g, breakEven: l / (l + g) };
  }
  var api = { placeProbs: placeProbs, equity: equity, bubbleFactor: bubbleFactor };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ICM = api;
})(this);
