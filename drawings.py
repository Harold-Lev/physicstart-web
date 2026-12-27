"""Inline, hand-drawn physics icons. No requests to third-party sites."""
from html import escape

# Each pictogram uses a 64-unit grid. The two curved strokes and tiny stars
# around featured objects share their own wider viewBox.
ICONS = {
    "gear": '<path stroke-width="4" d="M26 4h12l2 8 5 3 8-2 6 10-6 6v6l6 6-6 10-8-2-5 3-2 8H26l-2-8-5-3-8 2-6-10 6-6v-6l-6-6 6-10 8 2 5-3Z"/><circle cx="32" cy="32" r="10" stroke-width="4"/>',
    "eye": '<path stroke-width="4" d="M3 32Q31-7 61 32 32 71 3 32Z"/><circle cx="32" cy="32" r="9" stroke-width="4"/><path class="eye-slash" stroke-width="5" d="M10 9 54 55"/>',
    "sun": '<g stroke-width="4.5"><circle cx="32" cy="32" r="16" fill="#ffd667"/><path d="M32 3v6m0 46v6M3 32h6m46 0h6M11 11l5 5m32 32 5 5M11 53l5-5m32-32 5-5"/></g>',
    "moon": '<path stroke-width="4" fill="#a8caff" d="M39 5A27 27 0 1 0 59 40 25 25 0 0 1 39 5Z"/><path fill="#ffdb62" d="m49 9 3 7 7 3-7 3-3 7-3-7-7-3 7-3Z"/>',
    "upload": '<path stroke-width="4.5" d="M32 43V6M16 22 32 6l16 16M8 38v15q0 4 5 4h38q5 0 5-4V38"/>',
    "lock": '<path stroke-width="4" d="M17 26V20a15 15 0 0 1 30 0v6"/><rect x="9" y="25" width="46" height="34" rx="6" stroke-width="4" fill="#ffda69"/><path stroke-width="5" d="M32 40v7"/><circle cx="32" cy="39" r="3" fill="currentColor"/>',
    "bin": '<g stroke-width="4"><path d="M7 15h50M24 14l2-8h12l2 8M14 16l4 40q1 3 4 3h20q3 0 4-3l4-40M26 26l1 21m11-21-1 21"/></g>',
    "bulb": """
    <path fill="#ffdf67" d="M22 45c-.2-6-11-10-10-23C13 11 21 5 33 5c12 0 20 9 19 20-.6 10-10 14-10 20z"/>
    <path fill="#ffb947" stroke="none" d="M50 23c0 10-9 14-10 20H24l-1-4c14-1 22-6 27-16Z"/>
    <path fill="#d3e2e8" d="m22 44 20-.5-.6 8q0 5-9 5t-9-4z"/>
    <path d="m24 50 17-2m-14 9q5 8 11-.3"/>
    <path stroke="white" stroke-width="3.8" d="M18 23q1-8 8-10"/>
    <path stroke-width="3.6" d="m24 26 .1 1m15-1v1"/>
    <path stroke-width="2" d="M28 31q3.5 5 7 0"/>
    <path stroke="#f69273" stroke-width="3" d="M20 31h2m19 0h2"/>
    <path d="m6 15-3-2m55 2 3-3M5 30l-3 1m56-2 3 1"/>""",
    "atom": """
    <g transform="rotate(-12 32 32)" stroke-width="2.35">
    <ellipse rx="30" ry="11.4" cx="32" cy="32" fill="#d4eefc" fill-opacity=".65"/>
    <ellipse rx="30" ry="11.8" cx="32" cy="32" transform="rotate(60 32 32)"/>
    <ellipse rx="29.4" ry="11" cx="32" cy="32" transform="rotate(-60 32 32)"/>
    <circle cx="32" cy="32" r="6.2" fill="#fa7667"/>
    <circle cx="7" cy="38" r="4.1" fill="#63aeed"/>
    <circle cx="39" cy="8" r="4.1" fill="#ffdb61"/>
    <circle cx="52" cy="48" r="4.2" fill="#71caae"/>
    </g>""",
    "magnet": """
    <g transform="rotate(32 32 32)">
    <path fill="#f36b62" d="M10 10h14v25c0 14 17 14 17-.4L40 10h14l.5 25c.4 31-44 31-44 1z"/>
    <path fill="#fbfbfa" d="M10 10h14l-.1 12-13.7.2zM40 10h14l.1 12H40.5z"/>
    <path fill="#70b4ee" d="M41 22h13l.5 13q0 14-12 20l-6-12q5-2 4.5-9z"/>
    <path stroke="white" d="m15 28 .1 7m34-7q1 8-1 12"/>
    </g><path stroke-width="2.1" d="M14 8 9 5m12 0-1-3m35 6 2-5m.5 10 5-1"/>""",
    "planet": """
    <circle cx="32" cy="32" r="21" fill="#a3d5fe"/>
    <path d="M14 22c7 4 23 1 29-8M21 49c10 1 26-8 30-14" stroke="#599cdc" stroke-width="5"/>
    <path fill="#ffdd71" d="M11 32C-15 54 33 45 56 25q14-15-9-7l3 4C70 19 8 48 11 37z"/>
    <path stroke="#fff" d="m20 23 4-4"/><path d="M7 9h6m-3-3v6m44 35h6m-3-3v6"/>""",
    "book": """
    <g transform="rotate(-6 32 32)">
    <path fill="#72aeed" d="M2 13q16-4 30 2 14-5 29-2l1 42q-16-2-30 3-16-6-29-3z"/>
    <path fill="#fdfcfa" d="M6 9q12-4 26 3 16-6 26-2l.4 40q-14-2-26 4-13-6-26-4z"/>
    <path fill="#e6f3ff" stroke="none" d="M26 11q4 11 2 40l4 2 4-2q-2-20 0-39l-4 1z"/>
    <path d="m32 12 .2 42"/>
    <path fill="#fd7561" d="M43 9v19l4-4 4.5 4L51 8z"/>
    <g stroke-width="1.8"><path d="M13 17q7-.2 12 2M13 40q5-1 12 1M39 34q5-1 13-1M39 41q5-2 13-1"/>
    <path fill="#ffe181" d="m19 22 6 12-12-1z"/><path d="M25 34 15 29"/></g>
    </g>""",
    "practice": """
    <g transform="rotate(-7 28 33)">
    <path fill="#ffda69" d="m10 9 37 .6 1.5 48q-22 1-41 0L8 12Z"/>
    <path fill="white" stroke-width="1.8" d="M13 14h30v39H12z"/>
    <path fill="#cbd9e9" d="M19 14V8l5-.5q1-9 8 0l5 .4.3 6.1z"/>
    <path stroke-width="2" d="M26 23h11m-11 9h11m-11 9h6"/>
    <path stroke="#278264" d="m16 22 2 3 4-5m-6 12 2 3 4-5"/>
    <circle cx="19" cy="42" r="2.5" stroke-width="1.8"/></g>
    <g transform="rotate(29 49 35)" stroke-width="2.3">
    <path fill="#ffaDA0" d="M44 14q5-4 10 0v39l-5 9-5-9z"/>
    <path fill="#ffdf86" d="m44 24 10-.3V53l-5 9-5-9z"/>
    <path fill="#fff5e9" d="M44 53q5-2 10 0l-5 9z"/>
    <path d="M44 20h10m-5 9v18m0 12v1" stroke-width="1.8"/></g>""",
    "lab": """
    <g transform="rotate(6 30 35)">
    <path fill="#f3fdff" d="M21 9h17l.2 15L56 51q4 8-6 8L10 58q-9 0-5-8l16-26z"/>
    <path fill="#8de5cc" d="M14 35q9-4 16 0t15-1l11 17q4 8-6 8l-40-1q-9 0-5-8z"/>
    <path fill="#c2e3f9" d="M20 5h18q6 .2 3 6H19q-4-6 1-6Z"/>
    <path d="M32 19h5m-3 6h4m-7 4h9" stroke-width="1.8"/>
    <path stroke="#fff" stroke-width="3.4" d="m16 42-5 9m27 2 6 .1"/>
    <circle cx="26" cy="49" r="3.7" fill="#effff9" stroke-width="1.9"/>
    <circle cx="37" cy="44" r="2.6" fill="#fff" stroke-width="1.9"/></g>
    <circle cx="53" cy="20" r="4.5" fill="#9decd8" stroke-width="2.3"/>
    <circle cx="59" cy="8" r="2.5" fill="#bbf5ea" stroke-width="2"/>""",
    "apple": """
    <path d="M32 23Q35 11 26 4" stroke-width="3.5"/>
    <path fill="#86d39a" d="M33 15Q36 1 52 4 48 17 33 15Z"/>
    <path fill="#f67369" d="M31 21Q7 9 5 33c-1 13 10 33 23 26q4-2 9 0c16 7 26-18 21-32q-6-15-27-6Z"/>
    <path stroke="#ffd6c8" d="m12 29 4-5"/>
    <g fill="#fffbf1" stroke-width="2.6">
    <circle cx="20" cy="37" r="9.5"/><circle cx="44" cy="37" r="9.5"/></g>
    <path d="M5 33l5 2m20 1q2-2 4 0m20-2 5-2M28 48q4 5 8 0" stroke-width="2.2"/>
    <path d="M21 36v1.8M43 36v1.8" stroke-width="3.7"/>
    <path d="m13 47 3 .4m32-.4 2-.4" stroke="#ffc4b7" stroke-width="3"/>""",
    "search": '<circle cx="27" cy="26" r="18.5" stroke-width="5.5"/><path d="m41 40 15 16" stroke-width="6.5"/>',
    "arrow": '<path d="M6 33q19-2 50-1M40 16q8 10 17 16L40 48" stroke-width="5.6"/>',
    "back": '<path d="M57 32q-29 2-49 0l17-16M8 32l17 16" stroke-width="5.6"/>',
    "check": '<path d="m10 34 15 14 30-35" stroke-width="7"/>',
    "wrong": '<path d="m13 12 38 40M51 13 13 51" stroke-width="6.5"/>',
    "blank": '<circle cx="32" cy="32" r="18" stroke-width="4.5"/>',
    "send": '<path d="m5 26 54-20-15 53-13-20-14 11 3-17Zm15 7 39-27-28 33m-11-6 11 6" stroke-width="4"/>',
    "spark": '<path fill="#ffdc64" d="M32 3q3 26 26 28-22 4-26 29-4-26-26-29Q28 29 32 3Z" stroke-width="4"/>'
}


def icon(key, featured=False):
    picture = ICONS[key]
    viewbox = '0 0 64 64'
    if featured:
        viewbox = '-29 -5 122 76'
        picture = f"""
        <g stroke-width="2.1">
        <path d="M-17 14q1 9 8 10-7 1-8 10-1-9-8-10 7-1 8-10Z" fill="#ffdf64"/>
        <path d="M81 40q1 8 7 9-6 1-7 8-1-7-7-8 6-1 7-9Z" fill="#ffdf64"/>
        <path d="m66 14 6-7m-3 14 9-1m-84 27-7 4" />
        </g>{picture}"""
    return (f'<svg aria-hidden="true" focusable="false" class="{"drawing" if featured else "icon"} {key}" '
            f'viewBox="{viewbox}" fill="none" stroke="currentColor" stroke-width="2.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{picture}</svg>')


def brand():
    return '<span class="emblem">' + ''.join(icon(key) for key in ('bulb', 'atom', 'magnet')) + '</span>'


def avatar(user):
    if user['has_avatar']:
        return '<img class="avatar-img" src="/avatar" alt="" width="160" height="160">'
    return icon('planet')


def account_link(user, current=False):
    status = ' aria-current="page"' if current else ''
    return (f'<a class="account-link" href="/?p=profile" title="Hồ sơ cá nhân">'
            f'<span class="mini-avatar">{avatar(user)}</span>'
            f'<span class="account-text"><b>{escape(user["name"])}</b>'
            f'</span></a><a class="settings5" href="/settings"{status}>{icon("gear")}Cài đặt</a>')


def document(title, body, page="", theme="light"):
    from hub import ui_links
    theme = 'dark' if theme == 'dark' else 'light'
    color = '#131c2b' if theme == 'dark' else '#fbfaf6'
    kit='<link rel="stylesheet" href="/kit.css?v=57"><script defer src="/kit.js?v=57"></script>' if page in ('tools-page','tutor','theory','lab','book-page') else ''
    reading='<script defer src="/reading.js?v=57"></script>' if page in ('theory','tutor') else ''
    settings_js = '<script defer src="/settings.js?v=57"></script>' if page == 'settings' else ''
    workspace='<script defer src="/workspace.js?v=57"></script>' if page in ('theory','admin') else ''
    return f"""<!doctype html>
<html lang="vi" data-theme="{theme}"><head><meta charset="utf-8">
<meta name="google-site-verification" content="b2Gu8vf5aklWnF2Qpx0cBHd6Ze8i1vFjNyfdkVDBOdA" />                                                        
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{color}">
<title>{escape(title)} · PhysicStart</title>
<link rel="icon" href="/bulb192.png"><link rel="manifest" href="/app.webmanifest"><link rel="apple-touch-icon" href="/bulb192.png"><script defer src="/offline.js?v=57"></script>
<link rel="preload" href="/ink.woff?v=4" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/theme.css?v=57">
<link rel="stylesheet" href="/five.css?v=57"><script defer src="/five.js?v=57"></script><link rel="stylesheet" href="/platform57.css?v=57"><script defer src="/sync57.js?v=57"></script><script defer src="/site.js?v=57"></script>{workspace}{settings_js}{reading}{kit}<script defer src="/desk57.js?v=57"></script><script defer src="/command57.js?v=57"></script><script defer src="/personal57.js?v=57"></script></head><body class="{page}">{body}<footer id="foot5">PhysicStart v5.7 · {ui_links()}</footer></body></html>"""
