// Offline smoke test. Only synthetic nodes are used.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fn = vm.runInNewContext(fs.readFileSync(__dirname + '/../ClashVerge.js','utf8') + '\nmain');
const config = fn({dns:{enable:false,ipv6:false}, proxies:['香港 Test','美国 Test','🇸🇬 新加坡 Test','台湾 Test','Tokyo Test','套餐到期日期：测试'].map((name,i) => ({
  name, type:'socks5',server:'127.0.0.1',port:12000+i
}))});
const groups = config['proxy-groups'];
const sets = config['rule-providers'];
assert.equal(config.mode,'rule');
assert(config.ipv6 && config.dns.ipv6);
assert.equal(Object.keys(sets).length,37);
assert(groups.every(g=>g.type==='select' && g.proxies.length));
assert(!groups.some(g=>g.proxies.some(n=>n.includes('到期日期'))));
assert.equal(groups.find(g=>g.name==='🐟 漏网之鱼').proxies[0], 'DIRECT');
assert.equal(config.rules.at(-1), 'MATCH,🐟 漏网之鱼');
assert(config.rules.every(s=> !s.startsWith('RULE-SET,') || sets[s.split(',')[1]]));
assert(sets['LM-Telegram'].payload.includes('IP-CIDR6,2a0a:f280::/32,no-resolve'));
assert(config.rules.indexOf('RULE-SET,LM-TikTok,🚀 节点选择')<config.rules.indexOf('RULE-SET,LM-China_Domain,🔒 国内服务'));
assert(config.rules.some(l=>l.includes('(NETWORK,UDP),(DST-PORT,3478)')));
assert.throws(()=>fn({proxies:[]}));
assert.equal(fn({'proxy-providers':{example:{}}})['proxy-groups'][0].use[0],'example');
if(process.argv[2]) fs.writeFileSync(process.argv[2], JSON.stringify(config));
