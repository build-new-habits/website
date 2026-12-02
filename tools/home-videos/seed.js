// tools/home-videos/seed.js
// 2 Dec 2026 v1 - the made-up household the Home videos are captured with:
// a 3-bedroom home with a garden (Upkeep), Jo, Sam and two children,
// a list of dinners (four put on days, three waiting in the pool), a
// Christmas list, and a beef chilli in the freezer. Written only through
// the app's own data functions, in guest mode, on the capture's phone.
// capture_home_screens.py runs it once per tier before the shots.
async () => {
   const out = [];
   const up = await import('/js/data/upkeep.js');
   const L = await import('/js/data/planLists.js');
   const Hh = await import('/js/data/household.js');
   const R = await import('/js/data/recipeLibrary.js');
   const today = L.isoOf(new Date());
   await up.setUpHome({bedrooms:3, bathrooms:1, kids:true, pets:false, garden:true, binDay:2}, new Proxy({}, {get: () => 'while'}), today);
   const hh = await Hh.getHousehold({force:true});
   const members = (hh && (hh.data || hh).members) || [];
   try { if (members[0]) await Hh.updateMember(members[0].id, {display_name:'Jo'}); } catch(e){ out.push('rename '+e); }
   await Hh.addMember({display_name:'Sam', role:'adult'});
   await Hh.addMember({display_name:'Alex', role:'child', portion_factor:0.75});
   await Hh.addMember({display_name:'Mia', role:'child', portion_factor:0.5});
   const all = (await R.loadAllRecipes()).data;
   const by = new Map(all.map(r => [r.slug, r]));
   const pick = (s) => { const r = by.get(s); if (!r) out.push('missing '+s); return r; };
   const soon = await L.createList({title:'Dinners to have soon'});
   const names = ['aut-mushroom-lentil-cottage-pie','easy-fish-pie','chicken-stir-fry','spaghetti-puttanesca','butternut-risotto','sf-sweet-chilli-chicken','bday-chicken-fajitas'];
   const made = [];
   for (const s of names) { const r = pick(s); if (!r) continue; const a = await L.addItems(soon.data.id, '', {meal:{name:r.name, slug:r.slug}}); made.push(...(a.data||[])); }
   for (let i=0;i<4;i++) { const p = await L.placeItems([made[i].id], {iso:L.addDays(today,i), slot:'dinner'}, by); out.push('place '+JSON.stringify(p.ok?p.data.placed:p.error && p.error.message)); }
   const xmas = await L.createList({title:'Christmas', occasion_date: today.slice(0,4)+'-12-25'});
   for (const s of ['xmas-roast-turkey-crown','xmas-parsnip-apple-soup','xmas-smoked-haddock-fish-pie']) { const r = pick(s); if (r) await L.addItems(xmas.data.id, '', {meal:{name:r.name, slug:r.slug}}); }
   const ck = await L.addCooked({name:'Beef chilli', kept:'freezer', portions:4}, today); out.push('cooked '+ck.ok);
   return out.join('; ');
 }
