/* Texas Hold'em equity: exact enumeration of every remaining board, or Monte Carlo
   when random hands make the exact count too large. No dependencies.
   Card c = rank * 4 + suit, rank 0 = deuce ... 12 = ace, suit 0..3 = c d h s. */
(function (root) {
  "use strict";
  var RANKS = "23456789TJQKA";
  var SUITS = "cdhs";
  var CATS = ["High card", "One pair", "Two pair", "Three of a kind", "Straight",
    "Flush", "Full house", "Four of a kind", "Straight flush"];
  var EXACT_LIMIT = 3000000; // deals to enumerate before switching to Monte Carlo

  function cardName(c) { return RANKS[c >> 2] + SUITS[c & 3]; }

  // "As Kd", "AsKd", "10h 9h", "ah,kh" -> [cards] or throws
  function parseCards(text) {
    var s = String(text || "").replace(/10/g, "T").replace(/[^2-9tjqkaTJQKAcdhs♣♦♥♠]/gi, "");
    s = s.replace(/♣/g, "c").replace(/♦/g, "d").replace(/♥/g, "h").replace(/♠/g, "s");
    if (s.length % 2) throw new Error("Cannot read \"" + text + "\". Write each card as rank and suit, like As or Td.");
    var out = [];
    for (var i = 0; i < s.length; i += 2) {
      var r = RANKS.indexOf(s[i].toUpperCase());
      var u = SUITS.indexOf(s[i + 1].toLowerCase());
      if (r < 0 || u < 0) throw new Error("Cannot read \"" + s.substr(i, 2) + "\". Ranks are 2-9, T, J, Q, K, A; suits are c, d, h, s.");
      out.push(r * 4 + u);
    }
    return out;
  }

  var cnt = new Int32Array(13);
  var sm = new Int32Array(4);

  function popcount(x) { var n = 0; while (x) { x &= x - 1; n++; } return n; }

  function straightTop(m) { // highest card of the best straight in a rank mask, or -1
    var ext = (m << 1) | ((m >> 12) & 1); // bit 0 = ace played low
    for (var t = 13; t >= 4; t--) {
      var w = 0x1F << (t - 4);
      if ((ext & w) === w) return t - 1;
    }
    return -1;
  }

  function topRanks(m, k) { // top k ranks of a mask, packed in 4-bit slots
    var v = 0, got = 0;
    for (var r = 12; r >= 0 && got < k; r--) if (m & (1 << r)) { v = (v << 4) | r; got++; }
    while (got < k) { v <<= 4; got++; }
    return v;
  }

  // Score of the best 5-card hand among n cards (n <= 7). Higher wins; score >> 20 is the category.
  function score(cards, n) {
    var i, r, all = 0;
    for (i = 0; i < 13; i++) cnt[i] = 0;
    sm[0] = sm[1] = sm[2] = sm[3] = 0;
    for (i = 0; i < n; i++) {
      var c = cards[i];
      r = c >> 2;
      cnt[r]++;
      sm[c & 3] |= 1 << r;
      all |= 1 << r;
    }
    // With 7 cards or fewer a flush cannot coexist with quads or a full house.
    for (i = 0; i < 4; i++) {
      if (popcount(sm[i]) >= 5) {
        var sf = straightTop(sm[i]);
        if (sf >= 0) return (8 << 20) | sf;
        return (5 << 20) | topRanks(sm[i], 5);
      }
    }
    var quad = -1, t1 = -1, t2 = -1, p1 = -1, p2 = -1, p3 = -1;
    for (r = 12; r >= 0; r--) {
      if (cnt[r] === 4) quad = r;
      else if (cnt[r] === 3) { if (t1 < 0) t1 = r; else if (t2 < 0) t2 = r; }
      else if (cnt[r] === 2) { if (p1 < 0) p1 = r; else if (p2 < 0) p2 = r; else if (p3 < 0) p3 = r; }
    }
    if (quad >= 0) return (7 << 20) | (quad << 16) | (topRanks(all & ~(1 << quad), 1) << 12);
    if (t1 >= 0 && (t2 >= 0 || p1 >= 0)) return (6 << 20) | (t1 << 16) | (Math.max(t2, p1) << 12);
    var st = straightTop(all);
    if (st >= 0) return (4 << 20) | st;
    if (t1 >= 0) return (3 << 20) | (t1 << 16) | (topRanks(all & ~(1 << t1), 2) << 8);
    if (p2 >= 0) return (2 << 20) | (p1 << 16) | (p2 << 12) | (topRanks(all & ~(1 << p1) & ~(1 << p2), 1) << 8);
    if (p1 >= 0) return (1 << 20) | (p1 << 16) | (topRanks(all & ~(1 << p1), 3) << 4);
    return topRanks(all, 5);
  }

  function choose(n, k) {
    if (k < 0 || k > n) return 0;
    var v = 1;
    for (var i = 1; i <= k; i++) v = v * (n - k + i) / i;
    return Math.round(v);
  }

  // Validate input. hands: array of [c1, c2] or null (random hand). Returns deck of unused cards.
  function prepare(hands, board, dead) {
    var used = {};
    function take(c) {
      if (used[c]) throw new Error(cardName(c) + " is used twice.");
      used[c] = true;
    }
    if (hands.length < 2) throw new Error("Add at least two players.");
    if (hands.length > 6) throw new Error("Up to six players.");
    if (board.length > 5) throw new Error("The board has at most five cards.");
    if (board.length === 1 || board.length === 2) throw new Error("Enter the board as a flop (3 cards), a turn (4) or a river (5), or leave it empty.");
    hands.forEach(function (h) {
      if (h && h.length !== 2) throw new Error("Each hand needs exactly two cards, or leave it empty for a random hand.");
      if (h) h.forEach(take);
    });
    board.forEach(take);
    dead.forEach(take);
    var deck = [];
    for (var c = 0; c < 52; c++) if (!used[c]) deck.push(c);
    return deck;
  }

  function dealCount(hands, board, deck) {
    var left = deck.length, total = 1;
    hands.forEach(function (h) { if (!h) { total *= choose(left, 2); left -= 2; } });
    return total * choose(left, 5 - board.length);
  }

  function newResult(np) {
    var z = function () { var a = []; for (var i = 0; i < np; i++) a.push(0); return a; };
    var cats = [];
    for (var i = 0; i < np; i++) cats.push([0, 0, 0, 0, 0, 0, 0, 0, 0]);
    return { deals: 0, win: z(), tie: z(), equity: z(), cats: cats };
  }

  var seven = new Int32Array(7);
  var scores = new Int32Array(6);

  function showdown(hs, board, res) { // hs: array of [c1, c2], board: 5 cards
    var np = hs.length, best = -1, nb = 0, i;
    seven[2] = board[0]; seven[3] = board[1]; seven[4] = board[2]; seven[5] = board[3]; seven[6] = board[4];
    for (i = 0; i < np; i++) {
      seven[0] = hs[i][0]; seven[1] = hs[i][1];
      var s = score(seven, 7);
      scores[i] = s;
      res.cats[i][s >> 20]++;
      if (s > best) { best = s; nb = 1; } else if (s === best) nb++;
    }
    for (i = 0; i < np; i++) {
      if (scores[i] === best) {
        if (nb === 1) res.win[i]++; else res.tie[i]++;
        res.equity[i] += 1 / nb;
      }
    }
    res.deals++;
  }

  // Exact enumeration as a resumable job: call step(n) until it returns true.
  function exactJob(hands, board, deck) {
    var np = hands.length, res = newResult(np);
    var randomIdx = [];
    hands.forEach(function (h, i) { if (!h) randomIdx.push(i); });
    // all ordered assignments of distinct two-card hands to the random seats
    var assigns = [[]];
    randomIdx.forEach(function () {
      var next = [];
      assigns.forEach(function (a) {
        var usedA = {};
        a.forEach(function (h) { usedA[h[0]] = usedA[h[1]] = true; });
        for (var x = 0; x < deck.length; x++) {
          if (usedA[deck[x]]) continue;
          for (var y = x + 1; y < deck.length; y++) {
            if (usedA[deck[y]]) continue;
            next.push(a.concat([[deck[x], deck[y]]]));
          }
        }
      });
      assigns = next;
    });
    var ai = -1, hs = null, rest = null, k = 5 - board.length, idx = null, full = board.slice();
    function nextAssign() {
      ai++;
      if (ai >= assigns.length) return false;
      var a = assigns[ai], usedA = {};
      hs = hands.map(function (h) { return h; });
      randomIdx.forEach(function (seat, j) { hs[seat] = a[j]; usedA[a[j][0]] = usedA[a[j][1]] = true; });
      rest = deck.filter(function (c) { return !usedA[c]; });
      idx = [];
      for (var i = 0; i < k; i++) idx.push(i);
      return true;
    }
    var started = nextAssign();
    return {
      result: res,
      step: function (budget) {
        if (!started) return true;
        while (budget-- > 0) {
          for (var i = 0; i < k; i++) full[board.length + i] = rest[idx[i]];
          showdown(hs, full, res);
          // advance the board combination
          var j = k - 1;
          while (j >= 0 && idx[j] === rest.length - k + j) j--;
          if (j < 0) { if (!nextAssign()) { started = false; return true; } continue; }
          idx[j]++;
          for (var m = j + 1; m < k; m++) idx[m] = idx[m - 1] + 1;
        }
        return false;
      }
    };
  }

  // Monte Carlo: deal the missing cards at random. rng() returns [0, 1).
  function monteCarloJob(hands, board, deck, trials, rng) {
    var np = hands.length, res = newResult(np), d = deck.slice(), full = board.slice(), k = 5 - board.length;
    rng = rng || Math.random;
    return {
      result: res,
      step: function (budget) {
        while (budget-- > 0 && res.deals < trials) {
          var top = 0;
          function draw() { // partial Fisher-Yates
            var j = top + Math.floor(rng() * (d.length - top));
            var t = d[top]; d[top] = d[j]; d[j] = t;
            return d[top++];
          }
          var hs = hands.map(function (h) { return h ? h : [draw(), draw()]; });
          for (var i = 0; i < k; i++) full[board.length + i] = draw();
          showdown(hs, full, res);
        }
        return res.deals >= trials;
      }
    };
  }

  // One call that plans the job. Returns {job, exact, total}
  function plan(hands, board, dead, trials, rng) {
    var deck = prepare(hands, board, dead);
    var total = dealCount(hands, board, deck);
    if (total <= EXACT_LIMIT) return { exact: true, total: total, job: exactJob(hands, board, deck) };
    return { exact: false, total: trials, job: monteCarloJob(hands, board, deck, trials, rng) };
  }

  // Synchronous run, for node tests.
  function run(hands, board, dead, trials, rng) {
    var p = plan(hands, board || [], dead || [], trials || 200000, rng);
    while (!p.job.step(1e6)) { /* keep going */ }
    return { exact: p.exact, result: p.job.result };
  }

  var api = { parseCards: parseCards, cardName: cardName, score: score, plan: plan, run: run,
    choose: choose, CATS: CATS, EXACT_LIMIT: EXACT_LIMIT };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.HoldemEquity = api;
})(this);
