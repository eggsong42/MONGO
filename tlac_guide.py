"""TLAC Guide, folded into MON GO (Ursie, 2 Jan 2027).

The old TLAC Guide bot was furniture: every so many messages it reposted a
channel's own description, so bots that can't see channel topics know where
they are and conversations stay on topic. It also answered a tag, and it had
"timed channels" that got the description on a schedule (handy for tagging
bots into rounds, since a description can contain mentions).

Same behaviour here, running inside MON GO:
  - every GUIDE_CHECK_INTERVAL_MINUTES (60), each text channel in the guide's
    servers that has a description and has seen GUIDE_MESSAGE_THRESHOLD (15)
    messages since the last guide post gets the description again;
  - GUIDE_TIMED_CHANNELS get it GUIDE_TIMED_POSTS_PER_DAY times a day, spread out;
  - tagging MON GO's "TLAC guide" role (or typing !guide) posts it on demand;
  - !timed [n] (admins) shows or sets the timed rate, like the old bot.

Guide posts start with "**TLAC Guide**" exactly as before, so the first check
after the switch counts from the old bot's last post instead of reposting
everywhere. MON GO's spawn counters ignore these posts (only spawn posts reset
them), so the guide never changes spawn timing.
"""

from __future__ import annotations

import asyncio
import logging
import os
import random
import time

import discord

log = logging.getLogger("mongo.guide")


def _ids(name: str, default: str = "") -> set[int]:
    raw = os.getenv(name, default)
    return {int(x) for x in raw.replace(" ", "").split(",") if x.strip().isdigit()}


GUIDE_ENABLED = os.getenv("GUIDE_ENABLED", "true").strip().lower() not in {"0", "false", "no", "off"}
GUIDE_GUILD_IDS = _ids("GUIDE_GUILD_IDS", "1506156039693930578")   # TLAC only by default
EXCLUDED_CHANNELS = _ids("GUIDE_EXCLUDED_CHANNELS")
CHECK_INTERVAL = max(5, int(os.getenv("GUIDE_CHECK_INTERVAL_MINUTES", "60") or 60)) * 60
MESSAGE_THRESHOLD = max(1, int(os.getenv("GUIDE_MESSAGE_THRESHOLD", "15") or 15))
TIMED_CHANNELS = _ids("GUIDE_TIMED_CHANNELS")
TIMED_POSTS_PER_DAY = max(0, int(os.getenv("GUIDE_TIMED_POSTS_PER_DAY", "0") or 0))
ROLE_NAME = os.getenv("GUIDE_ROLE_NAME", "TLAC guide").strip().lower()
HEADER = "**TLAC Guide**"

# The guide keeps its own face: posts go out through a channel webhook named
# GUIDE_NAME wearing the old guide bot's picture. The picture is copied from
# the old bot's own posts the first time MON GO sees one (or GUIDE_AVATAR_URL)
# and saved, so it survives the old bot being deleted. No Manage Webhooks
# permission, or no picture yet: MON GO posts as itself instead.
GUIDE_NAME = os.getenv("GUIDE_NAME", "TLAC Guide").strip() or "TLAC Guide"
GUIDE_AVATAR_URL = os.getenv("GUIDE_AVATAR_URL", "").strip()
AVATAR_PATH = os.path.join(
    os.getenv("DATA_DIR") or ("/data" if os.path.isdir("/data") else os.path.dirname(os.path.abspath(__file__))),
    "tlac_guide_avatar.png",
)
_webhooks: dict[int, discord.Webhook | None] = {}
_avatar: bytes | None = None

_last_post: dict[int, int] = {}      # channel id -> id of the latest guide post
_timed_next: dict[int, float] = {}   # channel id -> unix time of next timed post
_timed_today: dict[tuple[str, int], int] = {}
_started = False
_is_admin = lambda uid: False        # set by start()


def is_guide_post(message) -> bool:
    return (message.content or "").startswith(HEADER)


def reminder_text(topic: str) -> str:
    return f"{HEADER}\n\n**Where you are:**\n\n{topic}"


def _guide_here(channel) -> bool:
    guild = getattr(channel, "guild", None)
    return (
        GUIDE_ENABLED
        and isinstance(channel, discord.TextChannel)
        and guild is not None
        and guild.id in GUIDE_GUILD_IDS
        and channel.id not in EXCLUDED_CHANNELS
    )


def _load_avatar() -> bytes | None:
    global _avatar
    if _avatar is None and os.path.exists(AVATAR_PATH):
        try:
            with open(AVATAR_PATH, "rb") as f:
                _avatar = f.read() or None
        except OSError:
            pass
    return _avatar


async def remember_face(author) -> None:
    """Keep the old guide bot's picture the first time we meet one of its posts."""
    global _avatar
    if _load_avatar() or getattr(author, "bot", False) is False:
        return
    try:
        data = await author.display_avatar.replace(format="png", size=256).read()
    except Exception as e:
        log.warning("[guide] couldn't copy the old guide's picture: %s", e)
        return
    _avatar = data
    try:
        with open(AVATAR_PATH, "wb") as f:
            f.write(data)
        log.info("[guide] saved the old guide's picture (%d bytes)", len(data))
    except OSError as e:
        log.warning("[guide] couldn't save the picture: %s", e)


async def _fetch_avatar_url() -> None:
    global _avatar
    if _load_avatar() or not GUIDE_AVATAR_URL:
        return
    try:
        import aiohttp
        async with aiohttp.ClientSession() as s, s.get(GUIDE_AVATAR_URL) as r:
            if r.status == 200:
                _avatar = await r.read()
                with open(AVATAR_PATH, "wb") as f:
                    f.write(_avatar)
    except Exception as e:
        log.warning("[guide] couldn't fetch GUIDE_AVATAR_URL: %s", e)


async def _webhook(channel) -> discord.Webhook | None:
    if channel.id in _webhooks:
        return _webhooks[channel.id]
    hook = None
    try:
        for h in await channel.webhooks():
            if h.name == GUIDE_NAME and h.token:
                hook = h
                break
        if hook is None and _load_avatar():
            hook = await channel.create_webhook(name=GUIDE_NAME, avatar=_load_avatar(),
                                                reason="TLAC Guide now runs inside MON GO")
    except discord.Forbidden:
        log.info("[guide] no Manage Webhooks in #%s; posting as MON GO", channel.name)
    except Exception as e:
        log.warning("[guide] webhook trouble in #%s: %s", channel.name, e)
    if hook is not None or not _load_avatar():
        _webhooks[channel.id] = hook      # don't retry every post once we know
    return hook


async def _post(channel, topic: str) -> None:
    # Mentions in a description are deliberate (that's how timed rounds tag
    # bots in), so allow users and roles, as the old bot did; never @everyone.
    text = reminder_text(topic)[:2000]
    mentions = discord.AllowedMentions(users=True, roles=True, everyone=False)
    hook = await _webhook(channel)
    if hook is not None:
        try:
            msg = await hook.send(text, username=GUIDE_NAME, allowed_mentions=mentions, wait=True)
            _last_post[channel.id] = msg.id
            return
        except (discord.NotFound, discord.Forbidden):
            _webhooks.pop(channel.id, None)   # deleted webhook: make a new one next time
        except Exception as e:
            log.warning("[guide] webhook post failed in #%s: %s", channel.name, e)
    msg = await channel.send(text, allowed_mentions=mentions)
    _last_post[channel.id] = msg.id


async def check_channel(client, channel) -> None:
    if not _guide_here(channel):
        return
    topic = (channel.topic or "").strip()
    if not topic:
        return
    try:
        last_id = _last_post.get(channel.id)
        if last_id is None:
            async for m in channel.history(limit=50):
                if is_guide_post(m):          # ours, or the old guide bot's
                    if m.webhook_id is None and m.author.id != client.user.id:
                        await remember_face(m.author)
                    last_id = m.id
                    _last_post[channel.id] = last_id
                    break
        if last_id is not None:
            count = 0
            async for _ in channel.history(limit=MESSAGE_THRESHOLD + 5, after=discord.Object(id=last_id)):
                count += 1
            if count < MESSAGE_THRESHOLD:
                return
    except discord.Forbidden:
        return
    except Exception as e:
        log.warning("[guide] couldn't read #%s: %s: %s", channel.name, type(e).__name__, e)
        return
    try:
        await _post(channel, topic)
        log.info("[guide] posted in #%s (%d chars)", channel.name, len(topic))
    except discord.Forbidden:
        log.warning("[guide] can't post in #%s (no permission)", channel.name)
    except Exception as e:
        log.warning("[guide] couldn't post in #%s: %s: %s", channel.name, type(e).__name__, e)


def _schedule_timed(cid: int) -> None:
    if TIMED_POSTS_PER_DAY <= 0:
        return
    gap = 24 * 3600 / TIMED_POSTS_PER_DAY
    _timed_next[cid] = time.time() + gap + gap * random.uniform(-0.15, 0.15)


async def fire_timed(channel) -> None:
    if not isinstance(channel, discord.TextChannel):
        return
    topic = (channel.topic or "").strip()
    if not topic:
        return
    key = (time.strftime("%Y-%m-%d"), channel.id)
    if _timed_today.get(key, 0) >= TIMED_POSTS_PER_DAY:
        return
    try:
        await _post(channel, topic)
        _timed_today[key] = _timed_today.get(key, 0) + 1
        log.info("[guide timed] posted in #%s (%d/%d today)", channel.name, _timed_today[key], TIMED_POSTS_PER_DAY)
    except Exception as e:
        log.warning("[guide timed] couldn't post in #%s: %s: %s", channel.name, type(e).__name__, e)


async def _find_old_face(client) -> None:
    """Before the first round: copy the old guide bot's picture from any of its posts."""
    for guild in client.guilds:
        if guild.id not in GUIDE_GUILD_IDS:
            continue
        for channel in guild.text_channels:
            if channel.id in EXCLUDED_CHANNELS or not (channel.topic or "").strip():
                continue
            try:
                async for m in channel.history(limit=50):
                    if is_guide_post(m) and m.webhook_id is None and m.author.id != client.user.id:
                        await remember_face(m.author)
                        if _load_avatar():
                            return
                        break
            except Exception:
                continue


async def guide_loop(client) -> None:
    await client.wait_until_ready()
    log.info("[guide] on: every %d min, after %d messages, %d excluded channel(s), servers %s",
             CHECK_INTERVAL // 60, MESSAGE_THRESHOLD, len(EXCLUDED_CHANNELS), sorted(GUIDE_GUILD_IDS))
    if not _load_avatar():
        await _find_old_face(client)
    while not client.is_closed():
        for guild in client.guilds:
            if guild.id not in GUIDE_GUILD_IDS:
                continue
            for channel in guild.text_channels:
                await check_channel(client, channel)
                await asyncio.sleep(1)
        await asyncio.sleep(CHECK_INTERVAL)


async def timed_loop(client) -> None:
    await client.wait_until_ready()
    for cid in TIMED_CHANNELS:
        _schedule_timed(cid)
    while not client.is_closed():
        if TIMED_POSTS_PER_DAY > 0:
            for cid in list(TIMED_CHANNELS):
                if time.time() < _timed_next.get(cid, 0):
                    continue
                try:
                    ch = client.get_channel(cid) or await client.fetch_channel(cid)
                except Exception:
                    _schedule_timed(cid)
                    continue
                await fire_timed(ch)
                _schedule_timed(cid)
        await asyncio.sleep(60)


def start(client, is_admin) -> None:
    """Call once from on_ready."""
    global _started, _is_admin
    _is_admin = is_admin
    if _started or not GUIDE_ENABLED:
        return
    _started = True
    asyncio.create_task(_fetch_avatar_url())
    asyncio.create_task(guide_loop(client))
    asyncio.create_task(timed_loop(client))


def _summoned(client, message) -> bool:
    """Someone tagged MON GO's TLAC guide role."""
    guild = getattr(message, "guild", None)
    me = guild.me if guild else None
    for role in getattr(message, "role_mentions", None) or []:
        if role.name.strip().lower() == ROLE_NAME and (me is None or role in me.roles):
            return True
    return False


async def on_message(client, message) -> bool:
    """Handle guide traffic. Returns True if the message was for the guide."""
    global TIMED_POSTS_PER_DAY
    if not GUIDE_ENABLED:
        return False
    channel = message.channel
    guild = getattr(channel, "guild", None)
    if guild is None or guild.id not in GUIDE_GUILD_IDS:
        return False
    text = (message.content or "")
    for m in getattr(message, "mentions", None) or []:
        text = text.replace(f"<@{m.id}>", "").replace(f"<@!{m.id}>", "")
    text = text.strip()
    low = text.lower()

    if low.startswith("!timed"):
        if not _is_admin(message.author.id):
            return True
        arg = text[6:].strip()
        if arg.isdigit():
            TIMED_POSTS_PER_DAY = int(arg)
            if TIMED_POSTS_PER_DAY == 0:
                _timed_next.clear()
                await channel.send("Timed guide posts **off**. Regular reminders still run.")
            else:
                for i, cid in enumerate(TIMED_CHANNELS):
                    _timed_next[cid] = time.time() + 60 + random.uniform(0, 60) + i * 30
                await channel.send(f"Timed guide posts set to **{TIMED_POSTS_PER_DAY}/day** per channel. First one in about 1-2 min.")
            log.info("[guide timed] set to %d/day by %s", TIMED_POSTS_PER_DAY, message.author)
        else:
            status = f"**{TIMED_POSTS_PER_DAY}/day**" if TIMED_POSTS_PER_DAY > 0 else "**off**"
            await channel.send(f"Timed guide posts: {status} across {len(TIMED_CHANNELS)} channel(s). "
                               "`!timed 3` to set, `!timed 0` to stop.")
        return True

    if not (low.startswith("!guide") or _summoned(client, message)):
        return False
    if not isinstance(channel, discord.TextChannel):
        return True
    topic = (channel.topic or "").strip()
    try:
        if not topic:
            await channel.send(f"{HEADER}\n\nThis channel has no description set.")
        else:
            await _post(channel, topic)
            log.info("[guide] summoned in #%s by %s", channel.name, message.author)
    except Exception as e:
        log.warning("[guide] couldn't answer in #%s: %s", getattr(channel, "name", "?"), e)
    return True
