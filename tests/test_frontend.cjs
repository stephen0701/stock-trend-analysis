const fs = require('fs');
const vm = require('vm');
const path = require('path');
const assert = require('assert');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'app/index.html'), 'utf8');
const code = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].at(-1)[1];
function run(value, bad = true) {
 const elements = {};
 const context = {window:{}, document:{getElementById:id=>elements[id] ||= {textContent:'',innerHTML:''},querySelectorAll:()=>[]}, localStorage:{getItem:()=>JSON.stringify([{ticker:'NVDA',shares:2,price:100}])}};
 vm.createContext(context);
 vm.runInContext(fs.readFileSync(path.join(root,'app/data.js'),'utf8'),context);
 if(bad) for(const s of Object.values(context.window.APP_DATA.stocks)) {s.close[s.close.length-1]=value; s.dayHigh=value;}
 for(const s of Object.values(context.window.APP_DATA.stocks)) s.quoteStatus = {missingDates:['2026-09-22']};
 vm.runInContext(code, context);
 assert(!elements.screen.innerHTML.includes('<small>報價日期'));
 if(!bad) assert(elements.screen.innerHTML.includes('行情未完整'));
 assert(!/NaN|非數值|Infinity/.test(elements.screen.innerHTML));
 if(bad) assert(elements.screen.innerHTML.includes('暫不判定趨勢'));
 if(bad) {vm.runInContext("renderDetail('NVDA')",context); assert(elements.screen.innerHTML.includes('暫不判定趨勢'));}
 vm.runInContext('renderPortfolio()',context);
 if(!bad) assert(elements.screen.innerHTML.includes('行情未完整'));
 assert(!/NaN|非數值|Infinity/.test(elements.screen.innerHTML));
 if(bad) assert(elements.screen.innerHTML.includes('總市值與總損益暫不計算'));
}
run(null, false); run(NaN); run(Infinity); run(null); run("bad");
const elements = {};
const context = vm.createContext({
 window: {APP_DATA: {updated: '2026-12-05 12:44 (台灣時間)', stocks: {ANT: {
  name: 'Anthropic', sub: 'AI', trend: 'pending', trendTerm: '日線資料累積中',
  trendDesc: '滿 65 個交易日後顯示完整技術分析。', daysToEarnings: null,
  priceDate: '2026-12-04', dates: ['2026-12-03', '2026-12-04'],
  close: [110, 111], dayHigh: 112, dayLow: 109,
  volume: [200, 300], spx: [110, 110.5], fundamentals: [], price_events: [], news: []
 }}}},
 document: {getElementById: id => elements[id] ||= {textContent: '', innerHTML: ''}, querySelectorAll: () => []},
 Chart: class {},
});
vm.runInContext(code, context);
assert.strictEqual(elements.session.textContent, '美股行情　12/04 收盤');
assert.strictEqual(elements.upd.textContent, '資料產生　12/05 12:44（台灣時間）');
assert(elements.screen.innerHTML.includes('Anthropic'));
vm.runInContext("renderDetail('ANT')", context);
assert(elements.screen.innerHTML.includes('US$111'));
assert(elements.screen.innerHTML.includes('滿 65 個交易日'));
assert(elements.screen.innerHTML.includes('走勢圖'));
assert(!/NaN|undefined|觀望為宜|技術指標面板/.test(elements.screen.innerHTML));
console.log('Frontend valid and invalid quote rendering: PASS');
