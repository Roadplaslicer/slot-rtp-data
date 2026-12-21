/* Omaha (PLO and PLO5) equity engine. No libraries. MIT.
   Card = 4 * rank + suit, rank 0..12 = 2..A, suit 0..3 = c d h s.
   Every hand plays exactly two hole cards and exactly three board cards. */
(function (root) {
  "use strict";
  var RANKS = "23456789TJQKA", SUITS = "cdhs";

  function parseCards(text) {
    var s = String(text || "").replace(/10/g, "T").replace(/[\s,]+/g, "");
    if (s.length % 2) throw new Error("Cannot read \"" + text + "\": every card is a rank and a suit, like As or Td.");
    var out = [];
    for (var i = 0; i < s.length; i += 2) {
      var r = RANKS.indexOf(s[i].toUpperCase()), u = SUITS.indexOf(s[i + 1].toLowerCase());
      if (r < 0 || u < 0) throw new Error("Unknown card \"" + s.substr(i, 2) + "\".");
      out.push(4 * r + u);
    }
    return out;
  }
  function cardName(c) { return RANKS[c >> 2] + SUITS[c & 3]; }

  /* Slow scorer for five ranks, used once to fill the lookup tables.
     Score = category * 2^20 + up to five 4-bit tie-breaking ranks. */
  function straightHigh(mask) {
    for (var h = 12; h >= 4; h--) if (((mask >> (h - 4)) & 31) === 31) return h;
    return (mask & 0x100F) === 0x100F ? 3 : -1; // A-2-3-4-5
  }
  function scoreRanks(rs, flush) {
    var cnt = [], mask = 0, i;
    for (i = 0; i < 13; i++) cnt[i] = 0;
    for (i = 0; i < 5; i++) { cnt[rs[i]]++; mask |= 1 << rs[i]; }
    var groups = [];
    for (i = 12; i >= 0; i--) if (cnt[i]) groups.push([cnt[i], i]);
    groups.sort(function (a, b) { return b[0] - a[0] || b[1] - a[1]; });
    var kick = 0;
    for (i = 0; i < groups.length; i++) kick = kick * 16 + groups[i][1];
    for (i = groups.length; i < 5; i++) kick *= 16;
    var sh = groups.length === 5 ? straightHigh(mask) : -1, cat;
    if (sh >= 0 && flush) return 8 * 1048576 + sh;
    if (groups[0][0] === 4) cat = 7;
    else if (groups[0][0] === 3 && groups[1][0] === 2) cat = 6;
    else if (flush) cat = 5;
    else if (sh >= 0) return 4 * 1048576 + sh;
    else if (groups[0][0] === 3) cat = 3;
    else if (groups[0][0] === 2 && groups[1][0] === 2) cat = 2;
    else if (groups[0][0] === 2) cat = 1;
    else cat = 0;
    return cat * 1048576 + kick;
  }
  var CATEGORY = ["High card", "Pair", "Two pair", "Three of a kind", "Straight", "Flush", "Full house", "Four of a kind", "Straight flush"];

  /* Table 1: any two hole ranks (169) x any three board ranks (2197), no flush. */
  var PLAIN = new Int32Array(169 * 2197);
  /* Table 2: flush by 13-bit rank mask of five distinct ranks. */
  var FLUSH = new Int32Array(8192);
  (function build() {
    for (var a = 0; a < 13; a++) for (var b = 0; b < 13; b++)
      for (var c = 0; c < 13; c++) for (var d = 0; d < 13; d++) for (var e = 0; e < 13; e++) {
        if (a === b && b === c && c === d && d === e) continue;
        PLAIN[(a * 13 + b) * 2197 + c * 169 + d * 13 + e] = scoreRanks([a, b, c, d, e], false);
      }
    for (var m = 0; m < 8192; m++) {
      var rs = [];
      for (var r = 0; r < 13; r++) if (m >> r & 1) rs.push(r);
      if (rs.length === 5) FLUSH[m] = scoreRanks(rs, true);
    }
  })();

  /* Precomputed two-card subsets of a hand. */
  function pairsOf(hand) {
    var P = [];
    for (var i = 0; i < hand.length; i++) for (var j = i + 1; j < hand.length; j++) {
      var x = hand[i], y = hand[j];
      P.push({
        key: ((x >> 2) * 13 + (y >> 2)) * 2197,
        suit: (x & 3) === (y & 3) ? (x & 3) : -1,
        mask: (1 << (x >> 2)) | (1 << (y >> 2))
      });
    }
    return P;
  }
  var TRI = [];
  for (var i = 0; i < 5; i++) for (var j = i + 1; j < 5; j++) for (var k = j + 1; k < 5; k++) TRI.push([i, j, k]);
  var tKey = new Int32Array(10), tSuit = new Int32Array(10), tMask = new Int32Array(10);
  function setBoard(b) {
    for (var t = 0; t < 10; t++) {
      var x = b[TRI[t][0]], y = b[TRI[t][1]], z = b[TRI[t][2]];
      tKey[t] = (x >> 2) * 169 + (y >> 2) * 13 + (z >> 2);
      tSuit[t] = ((x & 3) === (y & 3) && (y & 3) === (z & 3)) ? (x & 3) : -2;
      tMask[t] = (1 << (x >> 2)) | (1 << (y >> 2)) | (1 << (z >> 2));
    }
  }
  function bestOf(P) {
    var best = 0;
    for (var p = 0; p < P.length; p++) {
      var q = P[p];
      for (var t = 0; t < 10; t++) {
        var s = PLAIN[q.key + tKey[t]];
        if (q.suit === tSuit[t]) {
          var f = FLUSH[q.mask | tMask[t]];
          if (f > s) s = f;
        }
        if (s > best) best = s;
      }
    }
    return best;
  }
  /* Best Omaha hand for display: hole cards + five board cards. */
  function bestHand(hand, board) {
    setBoard(board);
    var s = bestOf(pairsOf(hand));
    return { score: s, name: CATEGORY[Math.floor(s / 1048576)] };
  }

  function check(hands, board, dead, size) {
    var seen = {}, all = [];
    hands.forEach(function (h) { if (h) all = all.concat(h); });
    all = all.concat(board, dead);
    all.forEach(function (c) {
      if (seen[c]) throw new Error("The card " + cardName(c) + " is used twice.");
      seen[c] = 1;
    });
    if (board.length > 5) throw new Error("A board has at most five cards.");
    if (board.length && board.length < 3) throw new Error("Enter the board from the flop on: three, four or five cards.");
    hands.forEach(function (h, n) {
      if (h && h.length !== size) throw new Error("Hand " + (n + 1) + " needs " + size + " cards for this game.");
    });
    return seen;
  }
  function choose(n, k) { var r = 1; for (var i = 1; i <= k; i++) r = r * (n - k + i) / i; return Math.round(r); }

  /* Shared result bookkeeping: equity share per player per board. */
  function Tally(n) { this.n = n; this.boards = 0; this.win = new Float64Array(n); this.tie = new Float64Array(n); this.eq = new Float64Array(n); this.eq2 = new Float64Array(n); }
  Tally.prototype.add = function (scores) {
    var top = 0, k = 0, i;
    for (i = 0; i < this.n; i++) { if (scores[i] > top) { top = scores[i]; k = 1; } else if (scores[i] === top) k++; }
    for (i = 0; i < this.n; i++) {
      if (scores[i] === top) {
        if (k === 1) this.win[i]++; else this.tie[i]++;
        this.eq[i] += 1 / k; this.eq2[i] += 1 / (k * k);
      }
    }
    this.boards++;
  };
  Tally.prototype.result = function (exact) {
    var N = this.boards, out = [];
    for (var i = 0; i < this.n; i++) {
      var m = this.eq[i] / N, v = Math.max(0, this.eq2[i] / N - m * m);
      out.push({ win: this.win[i] / N, tie: this.tie[i] / N, equity: m, se: exact ? 0 : Math.sqrt(v / N) });
    }
    return { exact: exact, boards: N, players: out };
  };

  /* Exact: every completion of the board. Processes `chunk` boards per call
     of step(), so a page can keep the screen responsive. */
  function exactJob(hands, board, dead, size) {
    var seen = check(hands, board, dead, size || hands[0].length);
    var rest = [];
    for (var c = 0; c < 52; c++) if (!seen[c]) rest.push(c);
    var need = 5 - board.length, P = hands.map(pairsOf), T = new Tally(hands.length);
    var idx = [], b = board.slice(), scores = new Int32Array(hands.length), done = false;
    for (var i = 0; i < need; i++) idx.push(i);
    var total = choose(rest.length, need);
    function next() { // advance the combination index
      var i = need - 1;
      while (i >= 0 && idx[i] === rest.length - need + i) i--;
      if (i < 0) return false;
      idx[i]++;
      for (var j = i + 1; j < need; j++) idx[j] = idx[j - 1] + 1;
      return true;
    }
    return {
      total: total,
      step: function (chunk) {
        for (var n = 0; n < chunk && !done; n++) {
          for (var i = 0; i < need; i++) b[board.length + i] = rest[idx[i]];
          setBoard(b);
          for (var p = 0; p < P.length; p++) scores[p] = bestOf(P[p]);
          T.add(scores);
          if (!need || !next()) done = true;
        }
        return done;
      },
      progress: function () { return T.boards / total; },
      result: function () { return T.result(true); }
    };
  }

  /* Monte Carlo: random boards, and random hands where a hand is null. */
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function monteCarloJob(hands, board, dead, size, samples, seed) {
    var seen = check(hands, board, dead, size), rand = rng(seed == null ? 20261221 : seed);
    var rest = [];
    for (var c = 0; c < 52; c++) if (!seen[c]) rest.push(c);
    var n = hands.length, need = 5 - board.length, T = new Tally(n);
    var fixedP = hands.map(function (h) { return h ? pairsOf(h) : null; });
    var randomCount = hands.filter(function (h) { return !h; }).length * size;
    if (randomCount + need > rest.length) throw new Error("Not enough cards left in the deck.");
    var deck = rest.slice(), b = board.slice(), scores = new Int32Array(n);
    return {
      total: samples,
      step: function (chunk) {
        for (var s = 0; s < chunk && T.boards < samples; s++) {
          var top = 0;
          function draw() { // partial Fisher-Yates
            var j = top + Math.floor(rand() * (deck.length - top)), x = deck[j];
            deck[j] = deck[top]; deck[top] = x; top++;
            return x;
          }
          for (var i = 0; i < need; i++) b[board.length + i] = draw();
          setBoard(b);
          for (var p = 0; p < n; p++) {
            var P = fixedP[p];
            if (!P) { var h = []; for (var q = 0; q < size; q++) h.push(draw()); P = pairsOf(h); }
            scores[p] = bestOf(P);
          }
          T.add(scores);
        }
        return T.boards >= samples;
      },
      progress: function () { return T.boards / samples; },
      result: function () { return T.result(false); }
    };
  }
  function runSync(job) { while (!job.step(100000)) {} return job.result(); }

  var api = { parseCards: parseCards, cardName: cardName, bestHand: bestHand, choose: choose,
    exactJob: exactJob, monteCarloJob: monteCarloJob, runSync: runSync, CATEGORY: CATEGORY };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.OmahaEquity = api;
})(this);
