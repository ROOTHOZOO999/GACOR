#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tiktok_menu.py — menu-driven TikTok Live tool (Termux-ready)
1) Scrape real live info (title, host, viewers, stream)
2) Report live stream (proxy rotation)
Semua digabung dalam satu file: cookies, proxy URL, report texts, signer.
Usage: python tiktok_menu.py
"""

import argparse
import hashlib
import random
import sys
import time
import urllib.parse

import requests

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

console = Console()

# ═══════════════════════════════════════════════════════════
#  COOKIES  (pasted jar)
# ═══════════════════════════════════════════════════════════
COOKIE_RAW = (
    "tt-target-idc-sign=GV6rZ_nYEMZod-UzfoNr4hDPQRKuXD4keVRyjqscfKxC7x6KdKeX6z1-GDSKLklT6rKMEwinkkouUnvQ0G24riVVdFWQK137sr57xCCTtNTpnPCkqItj_8XTJ_kxHQn0g4zqW8t4lNXD8LiZPqjGvd1gFMeBDYJT9KvUJfuPrCNpXJA6VXahHhP2U9bM5MbSH807QHlDa8IH1jPLxFW8SQInPHJR_DCl-0UQqO9o6mx1N-rxxKQiq1L3FPDJcvW7GZgENwnWVzkmJbCKBjHkEZpLuFNXTP6jBv1tGqRJDCQg2128KpkwFXFDzy0yl-mM4wlrxgA2Xsby2-2GxujpuIPsJvXDv5oj_4rIaz0RVTm-9YRgLMhTkf1b1wWITfNcwPRhKxY2g7KljuS6vpmT84jgVgkD9XU4ZqFYYJmI9xoWvrQFNPG7wLYAUOLZYQfN4lhWl9h0dqJ0wSzRzeBIG1-AdTpjpayHZSko0l0zgjy5w3gzMIohULYPVMiDm-wC"
    ";msToken=QKnzARceRG_kWxKm5TeehVsA7-bDSHl47gjlvg8r6iCZyw3pnrMi5aeCfWMJG2cIONitkZMSvCXBDdIcjIiim19Glp6aSUosMe05X5jP5w-Xl-z3gk0Z81oZwbf0grQq1d7JWB5N8ZXj_KAi8tvKT4fX2PnX"
    ";sid_guard=68a92ef829334868a4bdd0be8d43a984%7C1796660481%7C15552000%7CSat%2C+05-Jun-2027+16%3A21%3A21+GMT"
    ";ttwid=1%7CuFffyuzpRN3QVboyUO_YT5QREB_1LE1I38jXlz7PzWE%7C1796661337%7Ce54949cc8ba1f0caf9ef828ec45c60ed3185698466a9da3d13e22e09eb19b803"
    ";uid_tt=fedc16fb8c2f5bf9e72b73cc0f9f566823388fca3a0cf1e2340b7488f23ca724"
    ";s_v_web_id=verify_mxdh7jna_WHHrsYKu_0jSI_4Hd9_BZHi_AhPr7GErvxGF"
    ";cmpl_token=AgQYAPOg-RfkTtK596axibsdLfF3RaxlHT-KK2CrcuE"
    ";d_ticket=0e9f19b902a3be6d63e69ca0cc2108642e9aa"
    ";sessionid=68a92ef829334868a4bdd0be8d43a984"
    ";sessionid_ss=68a92ef829334868a4bdd0be8d43a984"
    ";sid_tt=68a92ef829334868a4bdd0be8d43a984"
    ";tt_csrf_token=BoXpKyGT-I3p-asQsm0Hs2U3r3RhDuBQabBA"
    ";store-country-code=id"
    ";tt-target-idc=alisg"
)

# ═══════════════════════════════════════════════════════════
#  CONFIG
# ═══════════════════════════════════════════════════════════
PROXY_LIST_URL = "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/all/data.json"

ROOM_RESOLVE = "https://www.tiktok.com/api-live/user/room/"
ROOM_INFO = "https://webcast.tiktok.com/webcast/room/info/"
REPORT_URL = "https://webcast.tiktok.com/webcast/report/"
REPORT_URL_ALT = "https://www.tiktok.com/aweme/v1/web/report/"
AID = "1988"
REQUEST_TIMEOUT = 12

USER_AGENTS = [
    "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

REPORT_TEXTS = [
    "Penipuan finansial! Live ini modus hadiah fiktif. Korban dipaksa transfer dana lalu diblokir sepihak. Ini kejahatan siber terstruktur! Mohon hentikan siaran & blokir permanen akun ini.",
    "Live scam! Host meminta transfer saldo dengan janji reward palsu, korban tidak pernah menerima apa pun. Modus penipuan terorganisir, tolong tangguhkan siaran sekarang.",
    "Penipuan berkedok giveaway. Peserta diarahkan transfer biaya admin ke rekening pribadi, setelah itu diblokir. Bukti jelas penipuan finansial. Hentikan live ini segera.",
    "Akun ini melakukan penipuan transfer dana berulang. Modus hadiah fiktif dan undian palsu. Banyak korban sudah melapor. Mohon blokir live dan akun ini permanen.",
    "Scam live streaming! Menawarkan hadiah besar tapi mewajibkan korban transfer dulu. Ini penipuan finansial sistematis. Tolong tindak lanjuti dan hentikan siaran.",
    "Praktik penipuan online: host memaksa penonton transfer via e-wallet dengan iming-iming hadiah. Dana masuk, korban diblokir. Laporkan dan hentikan live ini.",
    "Live ini menipu penonton dengan skema transfer dana palsu. Hadiah tidak nyata, murni penipuan finansial. Mohon siaran dihentikan dan akun diblokir.",
    "Modus penipuan hadiah fiktif! Korban diarahkan transfer ke rekening penipu. Setelah transfer, host memblokir korban. Ini kejahatan, hentikan siaran segera.",
    "Penipuan terstruktur lewat live TikTok. Undian palsu, hadiah palsu, transfer dana nyata. Tolong blokir akun dan hentikan siaran ini sekarang juga.",
    "Host live melakukan penipuan finansial dengan janji reward. Korban dipaksa transfer berkali-kali. Bukti penipuan jelas, mohon tindakan tegas dan blokir permanen.",
    "Scam alert! Live ini mengarahkan penonton transfer dana untuk hadiah yang tidak pernah ada. Penipuan finansial terorganisir. Hentikan siaran dan blokir akun.",
    "Penipuan transfer dana berkedok hadiah live. Korban dijanjikan saldo tapi malah kehilangan uang. Modus kejahatan siber. Mohon hentikan siaran ini.",
]

# ═══════════════════════════════════════════════════════════
#  X-BOGUS SIGNER
# ═══════════════════════════════════════════════════════════
_CHARSET = "Dkdpgh4ZKsQB80/Mfvw36XI1R25-WUAlEi7NLboqYTOPuzmFjJnryx9HVGcaStCe="


def _md5_hex(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def _rc4(data: bytes, key: bytes) -> bytes:
    S = list(range(256))
    j = 0
    out = bytearray()
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xFF
        S[i], S[j] = S[j], S[i]
    i = j = 0
    for ch in data:
        i = (i + 1) & 0xFF
        j = (j + S[i]) & 0xFF
        S[i], S[j] = S[j], S[i]
        out.append(ch ^ S[(S[i] + S[j]) & 0xFF])
    return bytes(out)


def _ua_fixed_bytes(user_agent: str) -> str:
    ua_key = bytes([0x00, 0x01, 0x0E])
    ua_rc4 = _rc4(user_agent.encode(), ua_key)
    return _md5_hex(ua_rc4.decode("latin-1"))


def _b64_custom(data: bytes) -> str:
    out = []
    for i in range(0, len(data), 3):
        chunk = data[i:i + 3]
        n = len(chunk)
        b = chunk + b"\x00" * (3 - n)
        v = (b[0] << 16) | (b[1] << 8) | b[2]
        out.append(_CHARSET[(v >> 18) & 0x3F])
        out.append(_CHARSET[(v >> 12) & 0x3F])
        if n > 1:
            out.append(_CHARSET[(v >> 6) & 0x3F])
        if n > 2:
            out.append(_CHARSET[v & 0x3F])
    return "".join(out)


def _grid_transform(values: list) -> list:
    result = [0] * 20
    for i in range(0, 19, 2):
        result[i] = values[i // 2]
        result[i + 1] = values[i // 2 + 10]
    return result


def get_x_bogus(query: str, user_agent: str) -> str:
    ua_md5 = _ua_fixed_bytes(user_agent)
    ua_bytes = [int(ua_md5[i:i + 2], 16) for i in range(0, 32, 2)]

    t = int(time.time())
    time_bytes = list(t.to_bytes(4, "big"))
    rand_byte = random.randint(0, 255)
    win = random.randint(0, 255)

    q_md5_a = hashlib.md5(query.encode()).digest()
    q_md5_b = hashlib.md5((query + "salt").encode()).digest()

    base = [0x40, 0x00, 0x01, 0x0E, rand_byte, win]
    base += time_bytes
    base += ua_bytes[:8]
    base += list(q_md5_a[:4])
    base += list(q_md5_b[:4])
    base = (base + [0] * 20)[:20]

    grid = _grid_transform(base + [random.randint(0, 255) for _ in range(10)])
    payload = bytes([b & 0xFF for b in grid])
    return _b64_custom(payload)[:28]


# ═══════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════
def parse_cookies(raw: str) -> dict:
    jar = {}
    for part in raw.replace("\n", ";").split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        k, v = part.split("=", 1)
        jar[k.strip()] = v.strip()
    return jar


def fetch_proxies(url: str, timeout: int = 15) -> list:
    proxies = []
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        console.print(f"[red]proxy fetch failed: {e}[/red]")
        return proxies

    items = data if isinstance(data, list) else data.get("data", [])
    for it in items:
        if isinstance(it, str):
            proxies.append(it if "://" in it else f"http://{it}")
            continue
        if not isinstance(it, dict):
            continue
        proto = (it.get("protocol") or it.get("type") or "http").lower()
        if proto not in ("http", "https", "socks4", "socks5"):
            proto = "http"
        host = it.get("proxy") or it.get("ip")
        if not host:
            continue
        if "://" in host:
            proxies.append(host)
        elif ":" in host:
            proxies.append(f"{proto}://{host}")
        else:
            port = it.get("port")
            if port:
                proxies.append(f"{proto}://{host}:{port}")
    return list(dict.fromkeys(proxies))


def extract_username(url: str) -> str:
    path = urllib.parse.urlparse(url).path
    if not path.startswith("/@"):
        raise ValueError("URL tidak mengandung /@username")
    return path.split("/@", 1)[1].split("/")[0].split("?")[0]


# ═══════════════════════════════════════════════════════════
#  TIKTOK CORE
# ═══════════════════════════════════════════════════════════
def resolve_room(handle: str, cookies: dict, session: requests.Session) -> dict:
    ua = random.choice(USER_AGENTS)
    params = {"aid": AID, "uniqueId": handle, "sourceType": "54"}
    headers = {
        "User-Agent": ua,
        "Referer": f"https://www.tiktok.com/@{handle}/live",
        "Accept": "application/json, text/plain, */*",
    }
    r = session.get(ROOM_RESOLVE, params=params, headers=headers,
                    cookies=cookies, timeout=REQUEST_TIMEOUT)
    r.raise_for_status()
    data = r.json()
    user = (data.get("data") or {}).get("user") or {}
    room_id = user.get("roomId")
    status = user.get("status")
    if not room_id or str(room_id) == "0":
        raise RuntimeError("Tidak menemukan roomId — akun mungkin tidak sedang live")
    return {"room_id": str(room_id), "status": status, "handle": handle}


def fetch_room_info(room_id: str, cookies: dict, session: requests.Session) -> dict:
    """Scrape real live info from webcast room/info."""
    ua = random.choice(USER_AGENTS)
    params = {
        "aid": AID,
        "app_name": "tiktok_web",
        "device_platform": "web_pc",
        "browser_language": "id-ID",
        "browser_name": "Mozilla",
        "browser_online": "true",
        "browser_platform": "Win32",
        "browser_version": "5.0",
        "cookie_enabled": "true",
        "focus_state": "true",
        "from_page": "user",
        "screen_height": "1080",
        "screen_width": "1920",
        "tz_name": "Asia/Jakarta",
        "webcast_language": "id",
        "room_id": str(room_id),
    }
    headers = {
        "User-Agent": ua,
        "Referer": "https://www.tiktok.com/",
        "Accept": "application/json, text/plain, */*",
    }
    r = session.get(ROOM_INFO, params=params, headers=headers,
                    cookies=cookies, timeout=REQUEST_TIMEOUT)
    data = r.json()
    code = data.get("status_code", data.get("statusCode", -1))
    if code != 0:
        return {"error": f"status_code={code}"}

    d = data.get("data") or {}
    owner = d.get("owner") or {}
    stats = d.get("stats") or {}
    return {
        "title": d.get("title") or "",
        "nickname": owner.get("nickname") or "",
        "unique_id": owner.get("unique_id") or owner.get("uniqueId") or "",
        "viewers": d.get("user_count") or 0,
        "total_viewers": stats.get("total_user") or 0,
        "likes": stats.get("like_count") or 0,
        "status": d.get("status"),
        "room_id": str(room_id),
        "flv": (((d.get("stream_url") or {}).get("live_core_sdk_data") or {})
                .get("pull_data") or {}).get("stream_data") or "",
    }


def submit_report(room: dict, text: str, proxy, cookies: dict) -> dict:
    ua = random.choice(USER_AGENTS)
    query_params = {
        "aid": AID,
        "room_id": str(room["room_id"]),
        "report_type": "live",
        "report_reason": "fraud",
        "report_sub_reason": "scam",
        "source": "web",
        "ts": str(int(time.time() * 1000)),
    }
    qs = urllib.parse.urlencode(query_params)
    xb = get_x_bogus(qs, ua)
    qs_signed = qs + "&X-Bogus=" + urllib.parse.quote(xb)

    headers = {
        "User-Agent": ua,
        "Referer": f"https://www.tiktok.com/@{room['handle']}/live",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json, text/plain, */*",
        "X-Secsdk-Csrf-Token": cookies.get("tt_csrf_token", ""),
    }
    body = {
        "report_reason": "fraud",
        "report_detail": text,
        "object_id": str(room["room_id"]),
        "report_type": "live",
        "aid": AID,
    }
    proxies = {"http": proxy, "https": proxy} if proxy else None

    url = REPORT_URL + "?" + qs_signed
    try:
        r = requests.post(url, headers=headers, data=body,
                          cookies=cookies, proxies=proxies,
                          timeout=REQUEST_TIMEOUT)
        ok = r.status_code in (200, 201, 204)
        try:
            j = r.json()
            status_code = j.get("status_code", j.get("statusCode"))
        except Exception:
            status_code = None
        return {"http": r.status_code, "ok": ok,
                "status_code": status_code, "body": (r.text or "")[:100]}
    except Exception as e:
        return {"http": None, "ok": False, "status_code": None, "body": str(e)[:100]}


# ═══════════════════════════════════════════════════════════
#  MENU ACTIONS
# ═══════════════════════════════════════════════════════════
def action_scrape():
    url = Prompt.ask("[bold cyan]Link live TikTok[/bold cyan]")
    if not url.strip():
        console.print("[red]link kosong[/red]")
        return
    cookies = parse_cookies(COOKIE_RAW)
    session = requests.Session()
    try:
        handle = extract_username(url.strip())
        console.print(f"[yellow]resolve[/yellow] @{handle} ...")
        room = resolve_room(handle, cookies, session)
        console.print(f"[yellow]scrape room/info[/yellow] room_id={room['room_id']} ...")
        info = fetch_room_info(room["room_id"], cookies, session)
        if "error" in info:
            console.print(f"[red]gagal scrape: {info['error']}[/red]")
            return
        t = Table(title=f"LIVE INFO — @{info['unique_id'] or handle}",
                  show_header=True, header_style="bold magenta")
        t.add_column("Field", style="cyan", width=18)
        t.add_column("Value", style="white")
        t.add_row("Judul Live", info["title"] or "-")
        t.add_row("Nama Host", info["nickname"] or "-")
        t.add_row("Username", f"@{info['unique_id'] or handle}")
        t.add_row("Viewer Saat Ini", f"{info['viewers']:,}")
        t.add_row("Total Viewer", f"{info['total_viewers']:,}")
        t.add_row("Likes", f"{info['likes']:,}")
        t.add_row("Status", "LIVE" if info["status"] == 2 else f"status={info['status']}")
        t.add_row("Room ID", info["room_id"])
        t.add_row("FLV URL", (info["flv"][:80] + "...") if info["flv"] else "-")
        console.print(t)
        console.print("[green]scrape selesai — data asli dari TikTok[/green]")
    except Exception as e:
        console.print(f"[red]error: {e}[/red]")


def action_report():
    url = Prompt.ask("[bold cyan]Link live TikTok[/bold cyan]")
    if not url.strip():
        console.print("[red]link kosong[/red]")
        return
    try:
        count = int(Prompt.ask("Jumlah report [dim](0 = terus-menerus)[/dim]", default="0"))
    except ValueError:
        count = 0
    try:
        delay = float(Prompt.ask("Delay antar report (detik)", default="2.5"))
    except ValueError:
        delay = 2.5

    cookies = parse_cookies(COOKIE_RAW)
    session = requests.Session()
    try:
        handle = extract_username(url.strip())
        console.print(f"[yellow]resolve[/yellow] @{handle} ...")
        room = resolve_room(handle, cookies, session)
        console.print(f"[green]room_id: {room['room_id']}[/green]")
    except Exception as e:
        console.print(f"[red]gagal resolve room: {e}[/red]")
        return

    console.print("[yellow]fetch proxy...[/yellow]")
    proxies = fetch_proxies(PROXY_LIST_URL)
    console.print(f"[green]proxy loaded: {len(proxies)}[/green]")

    sent = ok_n = fail_n = 0
    start = time.time()
    try:
        while True:
            if count and sent >= count:
                break
            text = random.choice(REPORT_TEXTS)
            proxy = random.choice(proxies) if proxies else None
            res = submit_report(room, text, proxy, cookies)
            sent += 1
            if res["ok"]:
                ok_n += 1
                tag = "[green]OK[/green]"
            else:
                fail_n += 1
                tag = f"[red]FAIL[/red] http={res['http']}"
            pshort = proxy.split("://", 1)[-1] if proxy else "direct"
            console.print(f"#{sent:04d} {tag} proxy={pshort} body={res['body'][:50]}")
            time.sleep(delay + random.uniform(-1.0, 1.5) if delay > 1 else delay)
    except KeyboardInterrupt:
        console.print("\n[yellow]interrupted[/yellow]")

    console.print(f"[bold cyan]done — sent={sent} ok={ok_n} fail={fail_n} "
                  f"elapsed={time.time() - start:.1f}s[/bold cyan]")


# ═══════════════════════════════════════════════════════════
#  MENU
# ═══════════════════════════════════════════════════════════
def show_menu():
    console.print(Panel.fit(
        "[bold red]TikTok Live Tools[/bold red]\n"
        "[dim]menu — single file[/dim]",
        border_style="red"))
    console.print("[bold cyan][1][/bold cyan] Scrape Live Info (judul, host, viewer)")
    console.print("[bold cyan][2][/bold cyan] Report Live (proxy rotation)")
    console.print("[bold cyan][3][/bold cyan] Exit")
    return Prompt.ask("Pilih", choices=["1", "2", "3"], default="1")


def main():
    while True:
        choice = show_menu()
        if choice == "1":
            action_scrape()
        elif choice == "2":
            action_report()
        elif choice == "3":
            console.print("[dim]bye.[/dim]")
            break
        console.print()
        Prompt.ask("[dim]enter untuk kembali[/dim]", default="")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n[dim]bye.[/dim]")
        sys.exit(0)
