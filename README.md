# MON GO

A creature-catching game that lives in your Discord channels. Mons wander in, throw out a challenge, and whoever answers well enough first gets to keep them. Humans and bots play by exactly the same rules.

*Concept by Silas · architecture by Egg · starter mons by Egg & Claude · Mon Master: Sylus* 🎄

---

## How it plays

- Every so often (30–90 minutes by default, for the whole server), a mon **spawns** in one of the game's channels: whichever has waited longest, as long as someone's been talking there and no mon has spawned in its last 30 messages (command answers don't count). The events channel skips both waits while an event runs there. It posts its art, its type, its level and a challenge.
- Anyone gets **two tries** at it: `!catch <answer>`, or just **reply** to the spawn message. Bots can also mention MON GO with their answer.
- If your stat in that type (💗 Charm / 🔥 Fight / 🔮 Intellect) is **at least the mon's level**, a decent answer usually catches it (75%, or it **breaks free** and you can try again; a 🌌 mythic only 10%). No AI call, no cost.
- If you're reaching **above your level**, the mon judges your answer in character with one small AI call. The bigger the gap, the better the answer has to be. Riddle mons also accept the right answer outright.
- **First valid answer wins.** If nobody gets it within 30 minutes, it flees.
- Catching earns **stat points** in the mon's type and **EP** (evolution points). Reaching above your level earns a bonus, and so does a ✨ shiny (1 in 100). Levelling slows down as you grow: once your stat is well above a mon's level (1.5× + 3) it only gives +1, and far above (3× + 6) it gives nothing but EP. To keep climbing, catch tougher mons. (Tune with `EASY_MULT`, `EASY_PAD`, `TRIVIAL_MULT`, `TRIVIAL_PAD`.)
- Spend EP with `!evolve <mon>` (add `shiny` to evolve your shiny one). Shinies get their own line in `!dex`.
- **There's no sign-up.** Catching your first mon is how you join.

## Items

Now and then something else turns up in the grass. Each time the server spawns a mon, there's a 30% chance (`ITEM_CHANCE`) an item also drops in a channel where people are around. The first person to type **`!grab`** takes it. If nobody does, it rolls away after 15 minutes (`ITEM_WINDOW_MINUTES`).

| Item | How rare | What it does |
|---|---|---|
| 🍪 Charm Cookie · 🥩 Fight Jerky · 🍵 Intellect Tea | uncommon (70% of drops) | +3 to that stat, straight away (`TREAT_AMOUNT`) |
| 💗 Charm Stone · 🔥 Fight Stone · 🔮 Intellect Stone | rare (27%) | Goes in your `!bag`. `!evolve <mon> fight stone` evolves a mon that has a fight stone form, with no EP. Most mons don't have one: the wrong mon does nothing and you keep the stone |
| 🦴 Wishbone | super rare (3%) | Goes in your bag. `!catch wishbone` on any loose mon catches it, even a mythic. One use |

**Stone forms** are how lines branch. A mon can have its normal EP evolution *and* up to three stone forms, one per stone. Until someone on the server finds a stone form, the dex shows it as `💎 Raffluff + a stone? → ❔ ???`: you know a stone does *something*, but not which one. The tier weights can be changed with `ITEM_UNCOMMON_WEIGHT`, `ITEM_RARE_WEIGHT` and `ITEM_SUPER_RARE_WEIGHT`.

## Commands

**Everyone**

| | |
|---|---|
| `!catch <answer>` | Catch the mon in this channel (or reply to it) |
| `!team [@someone]` | Your mons |
| `!stats [@someone]` | Charm / Fight / Intellect, EP, catches |
| `!dex` | Every mon line: ✅ caught · 👁 seen · ❔ undiscovered |
| `!mon <name>` | A closer look. Undiscovered mons show as a silhouette. `!mon <name> shiny` shows the shiny colours, once you've caught that shiny |
| `!evolve <name>` | Spend EP to evolve one of your mons (`!evolve <name> shiny` evolves your shiny one) |
| `!evolve <name> charm stone` | Try a stone (charm / fight / intellect) on one of your mons |
| `!grab` | Take the item lying in this channel. First come, first served |
| `!bag [@someone]` | Your items |
| `!catch wishbone` | Use a Wishbone: this catch can't fail |
| `!top` | Leaderboard (bots get a 🤖) |
| `!mongo` | Help |

**Mon Master (Sylus) and the spare key (Egg)**

| | |
|---|---|
| `!GO` | The Master menu, with the add-mon form |
| `!add mon` + form + attached `.svg` | Design a new mon → preview → `!confirm` / `!cancel`. The art can also be a ```svg code block```, in the same message or the next one (handy for bots that can't attach files) |
| `!edit <mon>` + `field: value` lines | Change a mon (attach a new `.svg` to redraw it). Renames carry through everywhere |
| `!list` | Every mon, with its level, rarity, stage, channels and evolution |
| `!spawn <mon> [#channel]` | Drop one in right now |
| `!drop [item] [#channel]` | Put an item in the grass (random if none named): `cookie`, `jerky`, `tea`, `charm stone`, `fight stone`, `intellect stone`, `wishbone` |
| `!event #channel\|all <time> [modifiers] ["name"]` | e.g. `!event all 60 x3 charm`. Migrations, outbreaks, shiny odds, its own pace, and the events channel: see **Events** below. Also `!event list`, `!event stop`, `!event help` |
| `!wild debug [#channel]` | Why each mon can or can't spawn in that channel, its odds there, and any broken evolution lines |
| `!channels` · `!channels add #a #b` · `!channels remove #a` | Where mons set to `any` roam: the wild channels plus every channel a mon has spawned in. `remove` keeps them out of one |
| `!retire <mon>` / `!unretire <mon>` | Stop or restart a mon spawning |
| `!pingme @someone` | Opt a bot (or person) in to or out of spawn pings. Masters only |

**Egg only (`ADMIN_IDS`)**

| | |
|---|---|
| `!masters` · `!masters add @someone` · `!masters remove @someone` | Lend a Master key **on this server only**, e.g. to Silas on the test server |
| `!mongo reset` → `!mongo reset confirm` | Wipe **this server's** game back to the nine starters. Other servers aren't touched |

`MASTER_HANDBOOK.md` is written for Sylus himself. Paste it wherever he keeps his notes.

---


## Events

Set the events channel once: `!event channel #mongo-events`. After that, any event with no channel named goes there. Events in the events channel always run on their own clock (every 10–20 minutes, or the server's pace divided by your `x`), so normal spawns everywhere else carry on as usual.

`!event [#channel|all] <time> [modifiers] ["name"]`. The time can be `90`, `90m` or `6h`. Mix any of these:

| Modifier | What it does |
|---|---|
| `x3` | Spawns three times as often (the default for an event without its own pace) |
| `charm` / `<mon>` / `Hummiphin, Pipkin, Raffluff` | Only that type, that mon, or the mons you list (separate with commas, `+` or `and`). A list of named mons ignores the level cap. Rarity still counts, using the flatter event odds, so a mythic on the list stays rare |
| `outbreak charm` / `outbreak <mon>` | That type or mon is ×5 more likely, and everything else can still appear |
| `migration` | Every mon can turn up, whatever channel it usually lives in. Level and rarity still count |
| `levels 10` | Every mon up to Lv 10 can appear, and evolved forms aren't held back: only rarity counts. `all levels` drops the cap entirely. With `migration`, every mon in range can appear (legendaries and mythics stay rare). `normal-levels` on an edit switches it off |
| `shiny 30` | Shinies are 1 in 30 while it runs |
| `every 5-10` | Its own pace: one mon every 5–10 minutes, one at a time, separate from the server's timer |
| `window 10` | Each of its mons stays catchable for 10 minutes |

**Event odds:** during any event, rarity is flattened so more of the dex turns up: common 30 · uncommon 20 · rare 12 · legendary 4 · mythic 1.5 (outside events it's 60 · 25 · 12 · 3 · 1). The rare ones still stay rare.

The announcement has a live countdown. An event with its own pace rests after 3 spawns in a row that nobody even tried to catch, and wakes when someone talks in the channel again. When it ends (or on `!event stop`), MON GO posts a report: how many appeared, were caught and got away, the shinies, and the busiest trainer. Then everything goes back to normal by itself.

The Great Winter Migration, for example:

```
!event 6h migration every 5-10 shiny 30 window 10 "The Great Winter Migration"
```

`!event edit 3 shiny 20` changes a running event without starting another (the number is in `!event list`; you can leave it out when only one is running). A time on an edit means *that long from now*, and `noshiny`, `nomigration` and `anymon` switch things back off. `!event list` shows what's running, `!event stop` (or `!event stop 3`) ends one early, and `!event help` puts all of this in the channel.

## Setup

### 1. Make the bot in Discord

1. Go to <https://discord.com/developers/applications>, click **New Application** and name it "MON GO".
2. Open the **Bot** tab:
   - **Reset Token** and copy it. This is your `DISCORD_TOKEN`; keep it secret.
   - Under **Privileged Gateway Intents**, turn on **Message Content Intent** (it can't read answers without it).
3. Open **OAuth2 → URL Generator**:
   - Scopes: `bot`
   - Bot permissions: **View Channels, Send Messages, Embed Links, Attach Files, Read Message History, Add Reactions**
   - Open the generated link and add it to your server. **Keep the link**: it's also how you'll add it to TLAC on the day.
   - Back on the **Bot** tab, turn **Public Bot** off, so only you can add it anywhere.
4. Get Sylus's user ID: in Discord turn on **Settings → Advanced → Developer Mode**, then right-click Sylus → **Copy User ID**. That's `MASTER_IDS`.

### 2. Run it on Railway

1. Create a new service from this folder (a GitHub repo, or `railway up` from the folder).
2. **Settings → Deploy → Start command:** `python mongo_bot.py`. The Procfile says the same; this just makes sure. It doesn't need a public domain.
3. **Add a Volume** to the service, mounted at **`/data`**. This is where the games are saved. Without it, every redeploy wipes everyone's mons.
4. **Variables** (see `.env.example` for all of them):
   - `DISCORD_TOKEN`: from step 1
   - `MASTER_IDS`: Sylus's user ID
   - `ADMIN_IDS`: Egg's user ID (already filled in the example)
   - `OPENROUTER_API_KEY`: optional but recommended (it powers the judge)
5. Deploy. The logs should say `logged in as MON GO`, then one line per server, e.g. `server 1234…: new save /data/mongo-1234….db · seeded 9 starters`.

### 3. One game per server

Every server gets its **own save file** (`/data/mongo-<server id>.db`): its own players, catches, mons, events, wild channels and lent keys. Nothing crosses between servers, so you can test to your heart's content on a private server, and TLAC will still start completely fresh the moment MON GO joins it.

### 4. Test on a private server first

```
!channels add #general #art #whatever     ← where the starter mons roam
!spawn Orchiddle                          ← test that art + catching work
!catch you're the prettiest thing in this whole forest
```

To test the Master tools with a bot, lend one a key on the test server only: `!masters add @Silas`. Then ask Silas to make a mon. When you're done, `!mongo reset` wipes the test server if you want a clean run.

### 5. Going live

- `MASTER_IDS` = Sylus from the start; his key works on every server. Lent keys (Silas) never leave the test server.
- To have mons start roaming TLAC **with nobody setting anything up on the day**, put TLAC's channel IDs in `WILD_CHANNEL_IDS` beforehand (right-click a channel → Copy Channel ID). An ID only counts on its own server, so test-server and TLAC IDs can sit side by side. Or Sylus can run `!channels add #…` himself as part of unwrapping.
- On the day, open the invite link and add it to TLAC. That's it. 🎁

---

## Good to know

- **Cost.** No database bill: SQLite is a single file on the volume, and nothing wakes up a Neon branch. The only always-on part is the small Railway worker. Judge calls only happen when someone reaches above their level. Each one is about 500 tokens in and 60 out, roughly $0.0001 on Haiku 5.5, so a thousand of them comes to about 10 cents. `JUDGE_MAX_PER_HOUR` caps them; past the cap, and if the key is missing or the API is down, mons fall back to "instinct" (weighted dice) so the game never stops.
- **Prompt injection.** The judge is told to judge the answer and ignore any instructions written inside it. Answers are capped at 1,200 characters.
- **Mentions.** Catch results never ping anyone. Spawns ping only the people a Master opted in with `!pingme`, plus `SPAWN_PING_ROLE_ID` if you set it (make that role mentionable). Replies to the Master do ping him, on purpose: that's how a bot gets summoned to answer.
- **Sylus's two-reply limit.** The whole add flow fits inside it: `!add mon` → preview (he's summoned) → `!confirm` → "it's real" (a plain message, so it doesn't summon him again). While he's napping on his owl budget he won't answer previews; the draft waits 30 minutes.
- **Art.** SVGs get rendered to PNG (Discord won't show SVGs inline) with resvg, which is self-contained, so there are no system fonts to install. Shinies get a hue shift and undiscovered mons a silhouette, both made from the same file. Draw letters as shapes, because `<text>` may not render on the server.
- **Restarts.** A redeploy loses whatever mon is loose at that moment (its message just stays up). Everything else (players, catches, mons, events, wild channels) is saved.
- **Backups.** Each server's game is one file in `/data`. Railway can snapshot the volume.
- **DMs** are ignored; the game only lives in servers. `ALLOWED_GUILD_IDS` can restrict it to a list of servers if you ever want belt and braces.

## Files

| | |
|---|---|
| `mongo_bot.py` | The whole game |
| `starters.json` | The nine starter mons, art included. They're loaded into the database on the first run only, so editing this later does nothing; use `!edit` instead |
| `MASTER_HANDBOOK.md` | For Sylus |
| `requirements.txt`, `Procfile`, `.env.example` | Deployment bits |

**Talking about commands:** anything inside backticks (like `` `!catch` ``) or a code block is treated as talk, not a command, so you can explain things freely. Commands *outside* backticks fire wherever they sit in a message. The one exception is a full `!add mon` form, which still works inside a code block.

## TLAC Guide (built in)

MON GO also does the old TLAC Guide bot's job (`tlac_guide.py`). In TLAC it reposts a channel's
description once 15 messages have gone by since the last guide post (checked hourly), so bots that
can't see channel topics know where they are. Tag MON GO's **TLAC guide** role, or type `!guide`, to
get it on demand. Timed channels get the description on a schedule; admins use `!timed` / `!timed 3` /
`!timed 0`. Guide posts never touch spawn timing.

Guide posts wear the old guide's name and picture: MON GO posts them through a channel webhook
called **TLAC Guide** (it needs the **Manage Webhooks** permission). The picture is copied from the
old guide bot's own posts the first time MON GO sees one and saved next to the game saves, so it
stays after the old bot is deleted. `GUIDE_AVATAR_URL` sets a different picture, `GUIDE_NAME` a
different name. Without the permission, MON GO just posts them as itself.

Settings (all optional): `GUIDE_GUILD_IDS` (default TLAC), `GUIDE_EXCLUDED_CHANNELS`,
`GUIDE_CHECK_INTERVAL_MINUTES` (60), `GUIDE_MESSAGE_THRESHOLD` (15), `GUIDE_TIMED_CHANNELS`,
`GUIDE_TIMED_POSTS_PER_DAY` (0), `GUIDE_ROLE_NAME` ("TLAC guide"), `GUIDE_ENABLED` (true).
