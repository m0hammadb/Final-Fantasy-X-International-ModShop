# FFX International Mod Studio v2.1.0
# Developed by Mohammad Bashirinia
# SPDX-License-Identifier: MIT
"""Data-driven playable presets. Each tuple: scope, field operations. All are original ideas."""
def mul(**kw):return {k:('Multiply',v,v) for k,v in kw.items()}
def setv(**kw):return {k:('Set',v,v) for k,v in kw.items()}
def rnd(**kw):return {k:('Random multiplier',*v) for k,v in kw.items()}
def add(**kw):return {k:('Add',v,v) for k,v in kw.items()}
def p(name,group,desc,*rules):return dict(name=name,group=group,description=desc,rules=rules)
P=[
 p('Ascension','Campaign','Regular enemies become much tougher; accelerated progression. Bosses are separately scaled.',('Regular',mul(hp=3,overkill=3,strength=1.3,magic=1.3,ap=3,overkill_ap=3,gil=2)),('Story boss',mul(hp=2,overkill=2,ap=3,overkill_ap=3,gil=2))),
 p('New Game Plus','Campaign','Long fights and faster Sphere Grid progression.',('Regular',mul(hp=5,overkill=5,strength=1.5,magic=1.5,ap=5,overkill_ap=5,gil=3)),('Story boss',mul(hp=3,overkill=3,ap=5,overkill_ap=5,gil=3))),
 p('Story Reborn','Campaign','Moderate difficulty bump with generous rewards.',('Regular',mul(hp=1.6,strength=1.15,magic=1.15,ap=2,overkill_ap=2,gil=2)),('Story boss',mul(hp=1.5,ap=2,overkill_ap=2))),
 p('Nightmare Pilgrimage','Campaign','Brutal damage, speed and health. May require early player-side cheats.',('Regular',mul(hp=6,overkill=4,strength=2,magic=2,agility=1.3,ap=8,overkill_ap=8,gil=4)),('Story boss',mul(hp=4,strength=1.5,magic=1.5,ap=6,overkill_ap=6))),
 p('Casual Replay','Campaign','Less grinding and shorter regular battles.',('Regular',mul(hp=.65,strength=.75,magic=.75,ap=4,overkill_ap=4,gil=3))),
 p('Boss Rush Preparation','Campaign','Regular battles quick; bosses considerably stronger.',('Regular',mul(hp=.5,ap=5,overkill_ap=5,gil=3)),('Story boss',mul(hp=4,overkill=3,strength=1.25,magic=1.25))),
 p('Glass Cannon World','Combat','Low HP, extreme physical and magical damage. Act first.',('Regular',mul(hp=.4,overkill=.6,strength=2.5,magic=2.5,ap=2,overkill_ap=2))),
 p('Colossus World','Combat','Huge HP pools without increasing enemy attack power.',('Regular',mul(hp=12,overkill=5,ap=6,overkill_ap=6,gil=4))),
 p('Armored Legion','Combat','Physical defense rises substantially; magic remains effective.',('Regular',add(defense=65)),('Regular',mul(hp=2,ap=3,overkill_ap=3))),
 p('Mage Hunters','Combat','Enemies become resistant to magic; physical attacks gain value.',('Regular',add(magic_defense=65)),('Regular',mul(hp=1.5,ap=2,overkill_ap=2))),
 p('Speed Demons','Combat','Enemy agility and luck rise. CTB pressure increases.',('Regular',add(agility=18,luck=15)),('Regular',mul(ap=3,overkill_ap=3))),
 p('Slow Titans','Combat','Very durable but slower foes.',('Regular',mul(hp=8,agility=.5,ap=5,overkill_ap=5,gil=3))),
 p('Magic Apocalypse','Combat','Magic-heavy foes gain power and MP; physical-only foes are less affected.',('Regular',mul(magic=3,mp=5,ap=3,overkill_ap=3))),
 p('Physical Apocalypse','Combat','High physical strength with reduced defense.',('Regular',mul(strength=2.5,defense=.5,ap=3,overkill_ap=3))),
 p('Lucky Fiends','Combat','High luck on regular enemies. Can make hits difficult.',('Regular',add(luck=50)),('Regular',mul(ap=4,overkill_ap=4))),
 p('One Hit Chaos','Combat','All classified regular fiends have 1 HP, but massive attack stats.',('Regular',setv(hp=1,overkill=1,strength=100,magic=100)),('Regular',mul(ap=2,overkill_ap=2))),
 p('Overkill Trials','Rewards','Overkill is harder but pays far more AP.',('Regular',mul(overkill=5,overkill_ap=10,ap=1.5))),
 p('Sphere Grid Sprint','Rewards','Rapid AP and moderate money without altering combat.',('All classified',mul(ap=10,overkill_ap=10,gil=2))),
 p('Gil Rush','Rewards','Massive battle gil gains.',('All classified',mul(gil=10))),
 p('Poverty Challenge','Rewards','Almost no gil from regular enemies; higher AP.',('Regular',mul(gil=.1,ap=2,overkill_ap=2))),
 p('No Grinding','Rewards','Large AP and gil multipliers for fewer encounters.',('All classified',mul(ap=20,overkill_ap=20,gil=5))),
 p('Fixed Bounty','Rewards','All regular foes give the same base AP and gil.',('Regular',setv(ap=300,overkill_ap=600,gil=500))),
 p('Wild Genetics','Randomizer','Seeded random health, damage, defenses and rewards.',('Regular',rnd(hp=(.5,5),strength=(.7,1.8),magic=(.7,1.8),defense=(.5,2),magic_defense=(.5,2),ap=(1,5),overkill_ap=(1,5),gil=(1,4)))),
 p('Chaos Economy','Randomizer','Random AP and gil; rewards can be poor or excellent.',('Regular',rnd(ap=(.1,10),overkill_ap=(.1,10),gil=(.1,12)))),
 p('Mutant Defenses','Randomizer','Seeded defense values change enemy archetypes.',('Regular',{'defense':('Random value',0,120),'magic_defense':('Random value',0,120)})),
 p('Unpredictable CTB','Randomizer','Random agility and luck. High values can be punishing.',('Regular',{'agility':('Random value',3,45),'luck':('Random value',10,55)})),
 p('Elite Hunter','Randomizer','Static seeded variants: same species stays enhanced across battles.',('Regular',rnd(hp=(1,10),strength=(1,2),magic=(1,2),ap=(2,8),overkill_ap=(2,8),gil=(2,5)))),
 p('Arena Ascended','Endgame','Arena creations get much larger HP pools and tougher attacks.',('Arena',mul(hp=3,overkill=2,strength=1.3,magic=1.3,ap=3,overkill_ap=3,gil=3))),
 p('Dark Aeon EX','Endgame','All Dark Aeons and Penance have twice the HP. Arms unchanged.',('Dark / Penance',mul(hp=2,overkill=2,strength=1.1,magic=1.1))),
 p('Superboss Marathon','Endgame','Arena and dark bosses have enormous HP. AI unchanged.',('Arena',mul(hp=5)),('Dark / Penance',mul(hp=5))),
 p('Accessible Endgame','Endgame','Reduce superboss health and attack stats for a shorter clear.',('Arena',mul(hp=.4,strength=.7,magic=.7)),('Dark / Penance',mul(hp=.4,strength=.7,magic=.7))),
 p('Regional Evolution','Campaign','Curated region samples receive escalating health and AP. Overlap uses last listed rule.',*((region,mul(hp=rate,overkill=rate,ap=rate,overkill_ap=rate,gil=2)) for region,rate in [('Besaid (core)',1.5),('Kilika (core)',2),('Miihen / Mushroom Rock (sample)',2.5),('Djose / Moonflow (sample)',3),('Thunder Plains (sample)',3.5),('Macalania (sample)',4),('Bikanel (sample)',4.5),('Calm Lands (sample)',5),('Cavern (sample)',6),('Gagazet / Zanarkand (sample)',7),('Omega Ruins (sample)',8)])),
 p('Legendary Dinonix','Experiments','The in-game verified HP experiment; plus proposed rewards.',([22],setv(hp=1400,overkill=2100,ap=90,overkill_ap=180,gil=270))),
 p('Tonberry Nightmare','Experiments','Tonberry, Master Tonberry and Don Tonberry gain HP. Karma behavior unchanged.',([223,224,317],mul(hp=4,ap=4,overkill_ap=4,gil=3))),
 p('Cactuar Jackpot','Experiments','Cactuar variants give huge AP and gil; their scripted escape remains.',([207,208,314],mul(ap=15,overkill_ap=15,gil=10))),
 p('Omega Reborn','Endgame','Curated Omega sample gets 4x HP and 5x AP.',('Omega Ruins (sample)',mul(hp=4,overkill=4,ap=5,overkill_ap=5,gil=3))),
]
PERKS=[('Time Master','Tidus','Once per battle, spend an extra turn on a non-damaging action (manual rule).'),('Berserker','Auron','Below half HP, prioritize Attack; allow one extra healing item afterward.'),('Divine Mercy','Yuna','One free healing item per battle in your manual ledger.'),('Arcane Focus','Lulu','Every third spell grants one perk token; track manually.'),('Alchemist','Rikku','Once per battle, refund one consumed item using your own CE table or honor system.'),('Soul Collector','Kimahri','After ten kills, award one training token.'),('Executioner','Wakka','After a critical hit, award one training token.'),('Treasure Hunter','Party','Award 2 loot tokens per victory rather than 1.'),('Second Chance','Party','One permitted reload after a defeat.'),('Blood Price','Party','Win with a character in critical HP for 2 extra tokens.'),('No Retreat','Party','Three victories without fleeing earn 1 token.'),('Aeon Bond','Yuna','Win using an aeon to earn 1 token.'),('Merchant','Party','Spend 3 tokens to permit one extra shop purchase.'),('Scholar','Party','Spend 3 tokens to permit one extra Sphere Grid activation.'),('Phoenix','Party','Spend 5 tokens to ignore one run defeat.'),('Duelist','Party','Win with one active damage dealer for 2 bonus tokens.'),('Explorer','Party','First win in a new region grants 2 tokens.'),('Overdrive Festival','Party','Use an Overdrive in each of 3 battles for 2 tokens.'),('Scavenger','Party','Steal before defeating each enemy to earn 1 token.'),('Iron Will','Party','Win without items to earn 1 bonus token.')]
CHALLENGES=[('Roguelike pilgrimage','Choose a perk every 5 wins; a wipe ends the run unless a perk allows a reload.'),('Aeon evolution','Track levels as victories with an aeon; use tokens for self-imposed unlocks.'),('Monster hunter','Track distinct species defeated and collect bounty tokens.'),('Ironman','No reloads after wipes; only memory-card saves.'),('Job lock','Each character may only use their assigned class skills.'),('Solo rotation','One main damage dealer per battle, rotating after each win.'),('No grid','Only activate nodes when a training token is spent.'),('Economy survival','Limit purchases to one per region plus merchant tokens.'),('Boss ladder','Complete progressively tougher custom formations; retreat ends a streak.')]

# Expanded static scenario library — all are eligible for the global quality modifier.
P += [
 p('HP Roulette','Randomizer','Some fiends are fragile, others become giant tanks.',('Regular',rnd(hp=(.12,12),overkill=(.2,6)))),
 p('MP Lottery','Randomizer','Huge variation in spell resources.',('Regular',rnd(mp=(.05,15)))),
 p('Brutal Strength Roulette','Randomizer','Physical damage stats swing wildly.',('Regular',rnd(strength=(.1,4.5)))),
 p('Arcane Roulette','Randomizer','Magical power and MP vary independently.',('Regular',rnd(magic=(.1,5),mp=(.2,8)))),
 p('Defense Roulette','Randomizer','Independent physical and magical defense rolls.',('Regular',{'defense':('Random value',0,200),'magic_defense':('Random value',0,200)})),
 p('Luck of Spira','Randomizer','Enemy luck varies from almost none to very high.',('Regular',{'luck':('Random value',1,100)})),
 p('Agility Frenzy','Randomizer','Wide CTB variability; fast enemies can be dangerous.',('Regular',{'agility':('Random value',1,65)})),
 p('AP Jackpot','Randomizer','A wide AP lottery for normal and overkill rewards.',('Regular',rnd(ap=(.05,25),overkill_ap=(.1,40)))),
 p('Gil Jackpot','Randomizer','Some species become extremely profitable.',('Regular',rnd(gil=(.05,40)))),
 p('Overkill Casino','Randomizer','Unpredictable threshold and payout.',('Regular',rnd(overkill=(.1,12),overkill_ap=(.05,30),ap=(.2,4)))),
 p('Chaos Plus','Randomizer','Randomize all twelve available fields.',('Regular',rnd(hp=(.3,8),mp=(.2,5),overkill=(.4,8),strength=(.4,3),defense=(.1,3),magic=(.4,3),magic_defense=(.1,3),agility=(.4,2),luck=(.3,3),gil=(.1,15),ap=(.1,15),overkill_ap=(.1,20)))),
 p('Arena Roulette','Endgame','Seeded superboss and arena variation.',('Arena',rnd(hp=(.2,4),strength=(.5,1.8),magic=(.5,1.8),ap=(.5,10)))),
 p('Dark Fortune','Endgame','Different Dark Aeon health and rewards.',('Dark / Penance',rnd(hp=(.35,3),ap=(.3,5),overkill=(.5,2)))),
 p('Boss Mutation','Randomizer','Random boss attributes; scripted thresholds may behave differently.',('Story boss',rnd(hp=(.5,3),strength=(.7,1.7),magic=(.7,1.7),ap=(.4,6),gil=(.4,6)))),
 p('Treasure Famine','Rewards','Low AP and money with randomized overkill jackpots.',('Regular',rnd(ap=(.1,.5),gil=(.1,.5),overkill_ap=(3,20)))),
 p('Rich Weaklings','Randomizer','Some weak enemies reward much more than expected.',('Regular',rnd(hp=(.1,.8),ap=(3,12),overkill_ap=(3,15),gil=(2,10)))),
 p('Fortified and Rich','Randomizer','Harder foes fund accelerated progression.',('Regular',rnd(hp=(2,8),defense=(1,2),magic_defense=(1,2),ap=(4,12),overkill_ap=(4,12),gil=(3,8)))),
 p('Minimal Grind Roulette','Randomizer','Rich encounters with a shorter fight duration.',('Regular',rnd(hp=(.3,1),ap=(3,18),overkill_ap=(4,20),gil=(2,10)))),
 p('All Classified Payout Lottery','Rewards','Random economy for all 215 classified records.',('All classified',rnd(ap=(.05,20),overkill_ap=(.05,30),gil=(.05,20)))),
 p('World Mutation','Randomizer','Large randomization covering all classified creatures.',('All classified',rnd(hp=(.5,4),strength=(.75,1.5),magic=(.75,1.5),agility=(.7,1.4),ap=(.5,5),overkill_ap=(.5,8),gil=(.5,5)))),
 p('Extreme Endgame','Endgame','Huge health jackpots and randomized offense.',('Arena',rnd(hp=(2,8),strength=(1,1.65),magic=(1,1.65))),('Dark / Penance',rnd(hp=(2,5),strength=(1,1.3),magic=(1,1.3)))),
 p('Overkill Or Bust','Rewards','Little normal AP; large overkill AP, varied threshold.',('Regular',rnd(ap=(.05,.25),overkill_ap=(5,25),overkill=(1,8)))),
 p('Uncertain World','Randomizer','Every major stat and economy field varies moderately.',('Regular',rnd(hp=(.5,2),mp=(.5,2),overkill=(.5,2),strength=(.5,2),magic=(.5,2),defense=(.5,2),magic_defense=(.5,2),agility=(.5,2),luck=(.5,2),ap=(.5,2),overkill_ap=(.5,2),gil=(.5,2)))),
 p('Early Game Jackpot','Campaign','Early curated region samples feature accelerated randomized rewards.',('Besaid (core)',rnd(ap=(2,10),gil=(2,10),overkill_ap=(2,15))),('Kilika (core)',rnd(ap=(2,10),gil=(2,10),overkill_ap=(2,15)))),
]
