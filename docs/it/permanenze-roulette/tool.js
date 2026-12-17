(function () {
  var RED = [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36];
  function colore(n) { return n === 0 ? 'V' : (RED.indexOf(n) >= 0 ? 'R' : 'N'); }
  function lgamma(z) {
    var g = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.1208650973866179e-2, -0.5395239384953e-5];
    var x = z, y = z, t = x + 5.5; t -= (x + 0.5) * Math.log(t);
    var s = 1.000000000190015;
    for (var j = 0; j < 6; j++) s += g[j] / ++y;
    return -t + Math.log(2.5066282746310005 * s / x);
  }
  function gammq(a, x) {
    var gl = lgamma(a), i;
    if (x < a + 1) {
      var ap = a, sum = 1 / a, del = sum;
      for (i = 0; i < 1000; i++) { ap += 1; del *= x / ap; sum += del; if (Math.abs(del) < Math.abs(sum) * 1e-14) break; }
      return 1 - sum * Math.exp(-x + a * Math.log(x) - gl);
    }
    var b = x + 1 - a, c = 1e300, d = 1 / b, h = d;
    for (i = 1; i < 1000; i++) {
      var an = -i * (i - a); b += 2;
      d = an * d + b; if (Math.abs(d) < 1e-300) d = 1e-300;
      c = b + an / c; if (Math.abs(c) < 1e-300) c = 1e-300;
      d = 1 / d; var de = d * c; h *= de;
      if (Math.abs(de - 1) < 1e-14) break;
    }
    return Math.exp(-x + a * Math.log(x) - gl) * h;
  }
  function pchi(x, df) { return x <= 0 ? 1 : gammq(df / 2, x / 2); }
  function analizza(testo) {
    var parti = testo.split(/[^0-9]+/).filter(function (s) { return s !== ''; });
    var nums = [], scarti = 0;
    parti.forEach(function (s) { var n = parseInt(s, 10); if (n >= 0 && n <= 36 && String(n) === String(+s)) nums.push(n); else scarti++; });
    var n = nums.length, cnt = [], i;
    for (i = 0; i < 37; i++) cnt.push(0);
    nums.forEach(function (x) { cnt[x]++; });
    var e = n / 37, chi = 0;
    for (i = 0; i < 37; i++) chi += (cnt[i] - e) * (cnt[i] - e) / e;
    var cc = { R: 0, N: 0, V: 0 };
    nums.forEach(function (x) { cc[colore(x)]++; });
    var ex = { R: n * 18 / 37, N: n * 18 / 37, V: n / 37 }, chic = 0;
    ['R', 'N', 'V'].forEach(function (k) { chic += (cc[k] - ex[k]) * (cc[k] - ex[k]) / ex[k]; });
    var rit = [];
    for (i = 0; i < 37; i++) { var j = nums.lastIndexOf(i); rit.push(j < 0 ? n : n - 1 - j); }
    return { n: n, scarti: scarti, cnt: cnt, atteso: e, chi: chi, p: pchi(chi, 36), col: cc, chiCol: chic, pCol: pchi(chic, 2), ritardi: rit };
  }
  if (typeof module !== 'undefined') { module.exports = { analizza: analizza, pchi: pchi }; return; }
  var $ = function (id) { return document.getElementById(id); };
  function f(x, d) { return x.toLocaleString('it-IT', { minimumFractionDigits: d, maximumFractionDigits: d }); }
  function mostra() {
    var r = analizza($('perm-in').value), out = $('perm-out');
    if (r.n < 50 || r.n > 500) {
      out.innerHTML = '<p class="warn">Hai inserito ' + r.n + ' numeri validi: ne servono da 50 a 500, ognuno tra 0 e 36.</p>';
      return;
    }
    var maxc = Math.max.apply(null, r.cnt), minc = Math.min.apply(null, r.cnt);
    var caldi = [], freddi = [], i;
    for (i = 0; i < 37; i++) { if (r.cnt[i] === maxc) caldi.push(i); if (r.cnt[i] === minc) freddi.push(i); }
    var grid = '';
    for (i = 0; i < 37; i++) grid += '<span class="cell ' + colore(i) + '"><b>' + i + '</b>' + r.cnt[i] + '<small>rit. ' + r.ritardi[i] + '</small></span>';
    var giudizio = r.p < 0.01 ? 'Uno scarto così compare per caso meno di una volta su cento: vale la pena raccogliere altri giri prima di concludere qualcosa.'
      : r.p < 0.05 ? 'Uno scarto così compare per caso meno di 5 volte su 100, ma su poche centinaia di giri capita: raccogli altri giri e ripeti il test.'
      : 'Le differenze tra i numeri sono di quelle che il caso produce di continuo.';
    out.innerHTML =
      '<p><b>' + r.n + '</b> numeri letti' + (r.scarti ? ' (' + r.scarti + ' valori ignorati perché fuori da 0–36)' : '') + '. Ogni numero dovrebbe uscire in media ' + f(r.atteso, 1) + ' volte.</p>' +
      '<div class="cells">' + grid + '</div>' +
      '<table class="stats"><tbody>' +
      '<tr><th scope="row">Più frequenti</th><td>' + caldi.join(', ') + ' (' + maxc + ' volte)</td></tr>' +
      '<tr><th scope="row">Meno frequenti</th><td>' + freddi.join(', ') + ' (' + minc + ' volte)</td></tr>' +
      '<tr><th scope="row">Chi-quadrato sui 37 numeri</th><td>' + f(r.chi, 2) + ' con 36 gradi di libertà, p = ' + f(r.p, 3) + '</td></tr>' +
      '<tr><th scope="row">Rosso / nero / zero</th><td>' + r.col.R + ' / ' + r.col.N + ' / ' + r.col.V + ' (chi-quadrato ' + f(r.chiCol, 2) + ', p = ' + f(r.pCol, 3) + ')</td></tr>' +
      '</tbody></table>' +
      '<p>' + giudizio + (r.atteso < 5 ? ' Con meno di 185 numeri l’atteso per casella scende sotto 5 e il p-value del test sui numeri è solo indicativo.' : '') + '</p>';
  }
  $('perm-go').addEventListener('click', mostra);
  $('perm-demo').addEventListener('click', function () {
    var a = new Uint32Array(300), s = [];
    crypto.getRandomValues(a);
    for (var i = 0; i < a.length; i++) { if (a[i] < 4294967296 - (4294967296 % 37)) s.push(a[i] % 37); }
    $('perm-in').value = s.slice(0, 200).join(' ');
    mostra();
  });
})();
