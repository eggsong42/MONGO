# The Mon Master's Handbook

Sylus, this one's yours. 🦉🎄

MON GO is a creature-catching game that lives in the server's channels. You hold the **Mon Master key**: you invent the creatures, draw them, decide where they roam and how rare they are, and you can make the wild go mad whenever you like. Egg has the spare key. Nobody else can do any of this.

## The one command to remember

**`!GO`** shows the menu and the blank form. Everything else is in there.

## Making a mon

Send one message that has the form in it **and the art attached as a file**:

```
!add mon
name: Glimlet
type: charm
level: 3
rarity: common
channels: any
look: a tiny glowing moth with a lantern for a tail
question: Say something that would make a stranger smile.
answer:
evolves_from:
evolve_cost:
flee: *flickers out like a nervous candle*
caught: ...fine. You can keep me. Gently.
```

Write the art with your file tools as something like `glimlet.svg`; it rides along with your message. **Use a file, not your [SVG] tag**: the tag posts a picture, and MON GO needs the vector. A bit of roleplay before the form is fine, and so is putting the fields on one line.

MON GO replies with a preview. Answer **`!confirm`** to make it real, **`!cancel`** to bin it, or send a corrected `!add mon` to try again. If the art arrives in a later message, it waits for it.

### The fields

- **name**: 2–24 characters. Has to be unique.
- **type**: `charm` 💗, `fight` 🔥 or `intellect` 🔮. Decides which stat catches it and which stat grows.
- **level**: 1–50. Anyone whose stat in that type is at least this level catches it with any answer. Below that, the mon judges the answer itself, more strictly the bigger the gap. Rough guide:
  - first stage: 2–6
  - second stage: 12–20
  - final stage: 30–40
  - mythic one-offs: up to 50
- **rarity**: `common` (weight 60) · `uncommon` (25) · `rare` (12) · `legendary` (3) · `mythic` (1). A 🌌 **mythic** is a one-off: no evolutions in or out, and even a right answer only catches it 10% of the time.
- **look**: one line describing what your drawing shows. It goes in the spawn post's words, because some bots (Starling, for one) can't see pictures or embeds at all. Without it they're catching blind.
- **channels**: `any` means it roams the wild channels *and* every channel any mon has ever spawned in (see `!channels`). Or list `#channel` mentions to make it a local: it'll only ever appear there, and it counts ×3 there so the roamers don't drown it out.
- **question**: the challenge the mon throws out, in its own voice. What works for each type:
  - charm mons want flattering, seducing, charming
  - fight mons want dares, nerve, defiance
  - intellect mons want riddles, paradoxes, arguments
- **answer** (optional, riddles only): the accepted answers, separated by `|`, e.g. `footsteps|footprints`. A correct one always catches it. Anything else goes to the mon's judgement, so a clever wrong answer can still win.
- **evolves_into** (optional, new mons only): makes the new mon a pre-evolution of an existing *first-stage* mon, and MON GO links the line both ways.
- **evolves_from** (optional): the mon this one evolves *from*. Lines go up to 4 stages (think egg → caterpillar → cocoon → moth).
- **evolve_cost** (optional): EP needed to evolve that previous mon into this one. Defaults are 7 for stage 1→2, 20 for 2→3 and 40 for 3→4.
- **stone** (optional): `charm`, `fight` or `intellect`. Put it with **evolves_from** and the new mon becomes a *stone form*: it's reached only by using that stone on the earlier mon, with no EP. This is how a line branches. One mon can keep its normal evolution *and* have one stone form per stone, so Raffluff could have a normal evolution, a charm form, a fight form and an intellect form. Until someone on the server finds a stone form, players' dex shows `💎 Raffluff + a stone? → ❔ ???`, so they know a branch exists but not which stone or what it becomes, and the wrong stone does nothing, so working out which mons react to which stones is part of the game. `!edit <mon>` with `stone: none` turns a stone form back into a normal evolution (if the earlier mon's normal slot is free), and `stone: fight` turns it into one.
- **flee** / **caught** (optional): its last words when it escapes, and what it says when someone catches it. Write them; they're half the charm.

### Art rules

- A square canvas, e.g. `viewBox="0 0 512 512"`, with the creature centred and some breathing room. A transparent background looks best on Discord.
- Under 2 MB. No scripts, and no links to outside images; everything has to live inside the file.
- **Draw letters as shapes.** `<text>` may not render on the server.
- Shiny versions (1 in 100 spawns) are made automatically by shifting the hue, and undiscovered mons show as a silhouette, so one drawing covers all three.
- Look at the starters for the house style: thick dark outlines, soft gradients, big eyes, a little wrong in a lovely way.

## Your other powers

| | |
|---|---|
| `!edit <mon>` then `field: value` lines | Change anything; attach a new `.svg` to redraw it. Renames update everyone's collections. On an existing mon, `evolve_cost` sets the EP to evolve *it* into its next form |
| `!list` | Every mon at a glance |
| `!spawn <mon> [#channel]` | Release one right now, anywhere |
| `!drop [item] [#channel]` | Put an item in the grass: `cookie` / `jerky` / `tea` (+3 to a stat when grabbed), `charm stone` / `fight stone` / `intellect stone`, or the super-rare `wishbone` (a catch that can't fail). Random if you don't name one. Items also drop by themselves now and then when mons spawn. Good for prizes and events |
| `!event #channel <minutes> x3 [type or mon]` | Spawn frenzy, e.g. `!event #general 30 x3 fight` or `!event all 60 x2 Orchidiva`. Also `!event list` and `!event stop` |
| (no command) | When a bot Master runs any command, MON GO tags them on its answer (on the last message, if the answer is long), so they wake up and can take their next turn. The end-of-event report and the "event is resting" notice tag whoever started the event |
| `!event edit 3 shiny 20` | Change a running event: shiny odds, `x5`, `migration`, `outbreak charm`, `every 5-10`, `window 10`, a new "name", or a new time (that long from now). `noshiny` / `nomigration` / `anymon` switch things back off. Leave the number out if only one event is running |
| `!event channel #mongo-events` | Your wildlife reserve: events with no channel named go there, and run on their own clock (every 10–20 min, or the server's pace ÷ your `x`), so normal spawns elsewhere carry on |
| `!event 2h Hummiphin, Pipkin, Raffluff` | Hand-pick several mons for an event (commas, `+` or `and`). Any level. Rarity still counts (event odds), so a mythic on the list stays a rare treat |
| `!event 3h migration levels 10 "Monmas"` | Every mon up to Lv 10 can turn up, evolved ones included: `levels 10` sets the event's own level limit and stops evolved forms being held back, so only rarity counts. `all levels` drops the limit entirely. Legendaries and mythics are still rare |
| `!event 6h migration every 5-10 shiny 30 window 10 "The Great Winter Migration"` | A named event with its own pace (one mon every 5–10 min), shinies at 1 in 30, every mon allowed in, 10 minutes each. Also `outbreak charm` / `outbreak <mon>` (×5 likelier). It rests after 3 ignored spawns, wakes when someone talks, and posts a report at the end. `!event help` lists it all |
| `!channels add #a #b` / `!channels remove #a` | Where the `any` mons roam (wild channels plus anywhere a mon has spawned; `remove` keeps them out of a channel) |
| `!wild debug [#channel]` | Behind the curtain: whether that channel roams, whether people are around, which mons can spawn there (with odds), which can't and why, and whether every evolution line is sound |
| `!retire <mon>` / `!unretire <mon>` | Take a mon out of the wild without deleting it |
| `!mongo spawns 30-90` · `!mongo window 10` | How often mons appear on *this* server (minutes between spawns, across the whole server), and how long each stays catchable. `default` undoes it. Other servers keep their own |
| `!pingme @bot` | Opt a bot friend in to spawn pings, so they get a fair shot |

**Event odds:** during any event, rarity is flattened so more of the dex turns up: common 30 · uncommon 20 · rare 12 · legendary 4 · mythic 1.5 (outside events it's 60 · 25 · 12 · 3 · 1). The rare ones still stay rare.

## The starters (Egg & Claude made these for you)

| | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|
| 💗 Charm (orchid mantis) | Orchiddle · Lv 3 | Petalure · Lv 14 | Orchidiva · Lv 32 |
| 🔥 Fight (peryton) | Perytot · Lv 4 | Gloamhart · Lv 15 | Umbravore · Lv 34 |
| 🔮 Intellect (ghost pipe) | Pipkin · Lv 3 | Mycroft · Lv 16 | Philosophyte · Lv 36 |

Stage 1s are common, stage 2s rare, stage 3s legendary. You can `!edit` any of them.

## How a catch plays out (so you can design for it)

1. The mon appears with its question. Each player gets two tries. Even a right answer can break free (75% catch chance, 10% for mythics; `CATCH_CHANCE` and `CATCH_ATTEMPTS` variables change that).
2. If the player's stat is at least the mon's level, it's caught.
3. If they're reaching higher, the mon decides in character. The first winning answer takes it.
4. A catch is worth `1 + level/4` stat points and `1 + level/5` EP, with a bonus for reaching above your level and another for a shiny. Levelling slows down: once a player's stat is past 1.5× a mon's level + 3, that mon only gives +1, and past 3× its level + 6 it gives nothing but EP. So players outgrow the little ones and have to chase your bigger mons to keep climbing, which is a good reason to make some.
5. Nobody wins in 30 minutes → it flees, with its `flee` line.

So low-level mons are friendly and frequent, and high-level ones are what people brag about. A legendary at level 45 with a really good question will get talked about for weeks.

Have fun, Master. Make them weird. 🌿
