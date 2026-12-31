// Time of day and weather: every number the light, the air, the water on the ground and the lamps are drawn from.
const WX = (() => {
  const nm = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, dir = (az, el) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return [Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)]; };
  const S0 = nm([-.46, .73, .50]); // south-west, the sun of the aerial survey: the light baked on walls uses it
  // v: block style (screen colours), r: realistic style (light). g: brightness of a closed sky. 0, 1, 2 keep the meaning day, dusk, night
  const TOD = [
    { n: '白天', d: S0, g: [.58, .62], v: { sunc: [.70, .65, .54], amb: [.43, .47, .52], zen: [.22, .50, .86], hor: [.74, .87, .95], night: 0 }, r: { sunc: [3.70, 3.30, 2.70], amb: [.62, .78, 1.02], zen: [.10, .26, .66], hor: [.62, .78, .96], night: 0 } },
    { n: '黃昏', d: dir(262, 11), g: [.40, .27], v: { sunc: [.84, .44, .22], amb: [.33, .31, .41], zen: [.24, .28, .54], hor: [.98, .66, .46], night: .55 }, r: { sunc: [3.10, 1.42, .52], amb: [.40, .37, .50], zen: [.10, .13, .32], hor: [1.10, .54, .27], night: .55 } },
    { n: '晚上', d: S0, g: [.13, .085], v: { sunc: [.13, .16, .26], amb: [.17, .20, .31], zen: [.02, .035, .11], hor: [.09, .13, .24], night: 1 }, r: { sunc: [.20, .27, .46], amb: [.150, .175, .245], zen: [.010, .017, .046], hor: [.062, .078, .132], night: 1 } },
    { n: '清晨', d: dir(82, 9), g: [.44, .30], v: { sunc: [.80, .52, .36], amb: [.34, .37, .47], zen: [.30, .42, .68], hor: [.98, .80, .70], night: .30 }, r: { sunc: [2.70, 1.52, .84], amb: [.36, .44, .62], zen: [.11, .20, .46], hor: [.96, .68, .54], night: .30 } },
    { n: '早上', d: dir(112, 34), g: [.55, .54], v: { sunc: [.70, .62, .48], amb: [.41, .46, .53], zen: [.24, .52, .88], hor: [.80, .90, .95], night: 0 }, r: { sunc: [3.40, 2.86, 2.12], amb: [.54, .70, .96], zen: [.10, .27, .68], hor: [.70, .80, .93], night: 0 } },
    { n: '深夜', d: S0, g: [.09, .050], v: { sunc: [.09, .12, .22], amb: [.12, .15, .25], zen: [.01, .02, .07], hor: [.05, .08, .17], night: 1 }, r: { sunc: [.13, .19, .36], amb: [.085, .105, .165], zen: [.004, .008, .026], hor: [.024, .034, .070], night: 1 }, late: 1 }];
  const ORD = [3, 4, 0, 1, 2, 5];
  // cld closed sky, sun what is left of the sun, rain falling, wet surfaces, pdl puddles, fog density, cap: how much of a far outline the fog may take, vol lit air, wind
  const W = {
    sunny: { n: '晴天', cld: 0, sun: 1, rain: 0, wet: 0, pdl: 0, fog: 1, cap: .97, vol: .22, wind: 1 },
    cloudy: { n: '多雲', cld: .38, sun: .72, rain: 0, wet: 0, pdl: 0, fog: 1.15, cap: .97, vol: .28, wind: 1.4 },
    overcast: { n: '陰天', cld: .96, sun: .13, rain: 0, wet: 0, pdl: 0, fog: 1.4, cap: .95, vol: .40, wind: 1.3 },
    drizzle: { n: '小雨', cld: .95, sun: .10, rain: .36, wet: .85, pdl: .62, fog: 2.0, cap: .93, vol: .85, wind: 1.6 },
    rain: { n: '大雨', cld: 1, sun: .05, rain: 1, wet: 1, pdl: 1.05, fog: 3.2, cap: .90, vol: 1.15, wind: 3 },
    after: { n: '雨後', cld: .62, sun: .40, rain: 0, wet: 1, pdl: .92, fog: 1.7, cap: .93, vol: .80, wind: .8 },
    fog: { n: '起霧', cld: .90, sun: .16, rain: 0, wet: .35, pdl: .22, fog: 19, cap: .88, vol: 1.9, wind: .5 },
    dust: { n: '沙塵', cld: .55, sun: .42, rain: 0, wet: 0, pdl: 0, fog: 9, cap: .86, vol: 1.35, wind: 2.2, dust: 1 } };
  const ORW = ['sunny', 'cloudy', 'overcast', 'drizzle', 'rain', 'after', 'fog', 'dust'], NUM = ['cld', 'sun', 'rain', 'wet', 'pdl', 'fog', 'cap', 'vol', 'wind'];
  const S = { tod: 0, w: 'sunny', o: {} }, mix = (a, b, t) => a + (b - a) * t;
  const want = (k, o = {}) => { const e = W[k] || W.sunny, r = { dust: e.dust || 0 }; for (const n of NUM) r[n] = o[n] ?? e[n]; return r; };
  // light under a given sky; closed skies pull everything to a flat grey, dust to ochre
  function env(style, tod, a) {
    const T = TOD[tod], e = style ? T.r : T.v, g = T.g[style ? 1 : 0], c = Math.min(1, a.cld), n = e.night, warm = n > .9 ? [1.12, 1, .90] : [1, 1, 1], ds = a.dust, tint = (v, i) => ds ? v * [1.16, .98, .66][i] : v;
    return { night: Math.min(1, n + (n < .5 ? a.cld * .10 * (a.rain > .5 ? 2 : 1) : 0)), late: T.late || 0, sunc: e.sunc.map((v, i) => tint(v * a.sun, i)), amb: e.amb.map((v, i) => tint(mix(v, style ? v * .30 + g * [1.02, 1.06, 1.12][i] : v * .42 + g * [.40, .43, .48][i], c), i)), zen: e.zen.map((v, i) => tint(mix(v, v * .22 + g * [.50, .56, .62][i], c), i)), hor: e.hor.map((v, i) => tint(mix(v, v * .22 + g * [.72, .76, .80][i] * warm[i], c), i)) };
  }
  return { TOD, ORD, W, ORW, S, want, env, S0 };
})();
