"""Templates HTML, CSS et JavaScript (en français) pour l'interface web ShareTik."""

import html as html_utils
import json
import urllib.parse

ICON_QR = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1"/>'
    '<path d="M14 14h3v3h-3zm4 4h3v3h-3zm0-4h3v1h-3zm-4 4h1v3h-1z"/>'
    '</svg>'
)
ICON_UPLOAD = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">'
    '<path d="M12 17V3m0 0-5 5m5-5 5 5M4 21h16"/>'
    '</svg>'
)
ICON_HOME = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>'
    '</svg>'
)
ICON_FOLDER_PLUS = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
    '<path d="M12 11v6m-3-3h6"/>'
    '</svg>'
)
ICON_MOVE = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
    '<path d="m10 13 4 0m-2-2 2 2-2 2"/>'
    '</svg>'
)
ICON_LIST = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>'
    '</svg>'
)
ICON_GRID = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>'
    '<rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'
    '</svg>'
)
ICON_PRINTER = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M6 9V3h12v6M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/>'
    '<rect x="6" y="14" width="12" height="7" rx="1"/>'
    '</svg>'
)
ICON_COPY = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>'
    '</svg>'
)
ICON_LOGOUT = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4m7 14 5-5-5-5m5 5H9"/>'
    '</svg>'
)
ICON_DOWNLOAD = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">'
    '<path d="M12 3v12m0 0-4-4m4 4 4-4M4 20h16"/>'
    '</svg>'
)
ICON_CHECK_ALL = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="m8 12 3 3 5-6"/>'
    '</svg>'
)
ICON_TRASH = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2m2 0v14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V6"/>'
    '<path d="M10 11v6m4-6v6"/>'
    '</svg>'
)
ICON_MORE_VERT = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">'
    '<circle cx="12" cy="5" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="12" cy="19" r="2"/>'
    '</svg>'
)
ICON_ARROW_LEFT = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M19 12H5m0 0 6 6m-6-6 6-6"/>'
    '</svg>'
)
ICON_WHATSAPP = (
    '<svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor">'
    '<path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2m5.79 14.01c-.24.68-1.41 1.3-1.95 1.38-.5.08-1.13.11-1.82-.11-.42-.13-.96-.31-1.65-.61-2.9-1.25-4.79-4.17-4.94-4.37-.14-.2-1.18-1.57-1.18-2.99 0-1.42.74-2.12 1.01-2.41.26-.29.58-.36.77-.36h.55c.18 0 .42-.07.66.5.24.58.82 2 .89 2.15.07.14.12.31.02.5-.1.19-.14.31-.29.48-.14.17-.31.38-.44.51-.14.14-.3.3-.13.59.17.29.75 1.24 1.61 2.01 1.11.99 2.04 1.3 2.33 1.44.29.14.46.12.63-.07.17-.19.72-.84.91-1.13.19-.29.38-.24.64-.14.26.1 1.68.79 1.97.94.29.14.48.22.55.34.07.12.07.7-.17 1.38"/>'
    '</svg>'
)

BASE_HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{page_title}</title>
    <style>
        :root {{
            --bg: #f3f5f8;
            --surface: #f8fafc;
            --card: #ffffff;
            --card-hover: #fbfcfe;
            --text: #1b1b1f;
            --muted: #5f6368;
            --accent: #0067c0;
            --accent-hover: #005a9e;
            --danger: #c42b1c;
            --success: #0f7b0f;
            --warning: #9d5d00;
            --border: rgba(0, 0, 0, 0.08);
            --border-strong: rgba(0, 0, 0, 0.14);
            --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.04), 0 0 1px rgba(0, 0, 0, 0.08);
            --shadow-card: 0 2px 8px rgba(0, 0, 0, 0.04), 0 0 1px rgba(0, 0, 0, 0.08);
            --shadow-hover: 0 8px 20px rgba(0, 0, 0, 0.08), 0 2px 6px rgba(0, 0, 0, 0.04);
            --shadow-dialog: 0 24px 48px rgba(0, 0, 0, 0.14), 0 4px 14px rgba(0, 0, 0, 0.06);
            --radius-sm: 6px;
            --radius-md: 8px;
            --radius-lg: 12px;
        }}
        * {{ box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI Variable', 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            margin: 0;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }}
        a, button, .btn, .icon-btn, .item-card, .item-main, .item-check, .select, .drop-zone, label[for], [role="button"] {{
            cursor: pointer;
        }}
        button:disabled, .btn:disabled {{
            cursor: not-allowed;
        }}
        /* Écran blanc animé lettre par lettre à chaque lancement du serveur */
        #sendray-splash {{
            position: fixed;
            inset: 0;
            z-index: 9999;
            background: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: opacity 0.45s cubic-bezier(0.22, 1, 0.36, 1);
            user-select: none;
        }}
        #sendray-splash.fade-out {{
            opacity: 0;
            pointer-events: none;
        }}
        .splash-word {{
            display: inline-flex;
            font-size: clamp(2.6rem, 7vw, 4.2rem);
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #0067c0;
        }}
        .splash-char {{
            display: inline-block;
            opacity: 0;
            transform: translateY(14px) scale(0.92);
            animation: splashCharIn 0.48s cubic-bezier(0.16, 1, 0.3, 1) forwards;
            animation-delay: calc(var(--i) * 210ms);
        }}
        @keyframes splashCharIn {{
            0% {{ opacity: 0; transform: translateY(14px) scale(0.92); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        header {{
            background: rgba(255, 255, 255, 0.86);
            backdrop-filter: blur(20px) saturate(150%);
            padding: 0.85rem 1.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            flex-wrap: wrap;
            position: sticky;
            top: 0;
            z-index: 100;
            border-bottom: 1px solid var(--border);
            box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }}
        .logo {{
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--accent);
            text-decoration: none;
            letter-spacing: -0.02em;
        }}
        .badge {{
            font-size: 0.72rem;
            font-weight: 600;
            padding: 0.22rem 0.6rem;
            border-radius: var(--radius-sm);
            border: 1px solid var(--border);
            color: var(--muted);
            background: var(--surface);
        }}
        .badge-warn {{ color: var(--warning); background: #fffbeb; border-color: #fde68a; }}
        .badge-lock {{ color: var(--success); background: #f0fdf4; border-color: #bbf7d0; }}
        .nav-links {{
            display: flex;
            align-items: center;
            gap: 0.55rem;
            flex-wrap: wrap;
        }}
        .btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.42rem;
            padding: 0.48rem 0.92rem;
            border-radius: var(--radius-sm);
            text-decoration: none;
            font-weight: 500;
            transition: all 0.15s ease;
            cursor: pointer;
            user-select: none;
            border: 1px solid transparent;
            font-size: 0.88rem;
            font-family: inherit;
        }}
        .btn-primary {{
            background-color: var(--accent);
            color: #ffffff;
            font-weight: 600;
            box-shadow: 0 1px 2px rgba(0, 103, 192, 0.22);
        }}
        .btn-primary:hover {{ background-color: var(--accent-hover); }}
        .btn-outline {{
            background-color: #ffffff;
            color: var(--text);
            border-color: var(--border-strong);
            box-shadow: var(--shadow-sm);
        }}
        .btn-outline:hover {{ background-color: #f5f7fa; }}
        .btn-danger {{
            background-color: var(--danger);
            color: #ffffff;
            font-weight: 600;
            box-shadow: 0 1px 2px rgba(196, 43, 28, 0.22);
        }}
        .btn-danger:hover {{ background-color: #a82316; }}
        .btn-sm {{ padding: 0.38rem 0.72rem; font-size: 0.82rem; }}
        main {{
            padding: 1.5rem;
            max-width: 1280px;
            margin: 0 auto;
            width: 100%;
            flex: 1;
        }}
        .breadcrumb {{
            margin-bottom: 1.25rem;
            color: var(--muted);
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.45rem;
        }}
        .breadcrumb a {{ color: var(--accent); text-decoration: none; font-weight: 500; }}
        .breadcrumb a:hover {{ text-decoration: underline; }}
        .toolbar {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
            align-items: center;
            margin-bottom: 1.5rem;
        }}
        .search-wrap {{ flex: 1; min-width: 220px; }}
        .input, .select {{
            width: 100%;
            padding: 0.62rem 0.9rem;
            border-radius: var(--radius-sm);
            background: #ffffff;
            border: 1px solid var(--border-strong);
            border-bottom: 2px solid rgba(0, 0, 0, 0.2);
            color: var(--text);
            font-size: 0.92rem;
            outline: none;
            font-family: inherit;
            box-shadow: var(--shadow-sm);
            transition: border-color 0.15s ease, box-shadow 0.15s ease;
        }}
        .input:focus, .select:focus {{
            border-color: var(--accent);
            border-bottom-color: var(--accent);
            box-shadow: 0 0 0 3px rgba(0, 103, 192, 0.12);
        }}
        .select {{ width: auto; cursor: pointer; }}
        .toolbar-actions {{ display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(175px, 1fr));
            gap: 1rem;
        }}
        .item-card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            padding: 1rem 0.85rem 0.85rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.55rem;
            position: relative;
            box-shadow: var(--shadow-card);
            transition: transform 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
        }}
        .item-card:hover {{
            transform: translateY(-2px);
            border-color: rgba(0, 103, 192, 0.35);
            background: var(--card-hover);
            box-shadow: var(--shadow-hover);
        }}
        .item-card.selected {{
            border-color: var(--accent);
            background: #f0f7ff;
            box-shadow: 0 0 0 1px var(--accent), var(--shadow-card);
        }}
        .item-check {{
            position: absolute;
            top: 0.6rem;
            left: 0.6rem;
            width: 1rem;
            height: 1rem;
            accent-color: var(--accent);
            cursor: pointer;
            z-index: 2;
        }}
        .item-main {{
            text-decoration: none;
            color: inherit;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 0.55rem;
            width: 100%;
            min-width: 0;
        }}
        .item-icon {{
            width: 3.35rem;
            height: 3.35rem;
            object-fit: contain;
            margin: 0.7rem 0;
        }}
        .item-preview {{
            width: 100%;
            height: 6.5rem;
            object-fit: cover;
            border-radius: var(--radius-sm);
            background: #f1f5f9;
            border: 1px solid var(--border);
        }}
        .item-name {{
            font-size: 0.88rem;
            font-weight: 500;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            width: 100%;
            text-align: center;
        }}
        .item-meta {{
            font-size: 0.74rem;
            color: var(--muted);
            display: flex;
            justify-content: space-between;
            align-items: center;
            width: 100%;
            gap: 0.4rem;
        }}
        .item-actions {{
            display: flex;
            align-items: center;
            gap: 0.3rem;
        }}
        .icon-btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 1.85rem;
            height: 1.85rem;
            border-radius: var(--radius-sm);
            border: 1px solid var(--border);
            background: #f8fafc;
            color: var(--accent);
            text-decoration: none;
            cursor: pointer;
            transition: background 0.15s ease, border-color 0.15s ease;
        }}
        .icon-btn:hover {{
            background: rgba(0, 103, 192, 0.1);
            border-color: rgba(0, 103, 192, 0.35);
        }}
        .icon-btn-danger {{
            border-color: rgba(196, 43, 28, 0.2);
            background: #fef2f2;
            color: var(--danger);
        }}
        .icon-btn-danger:hover {{
            background: #fee2e2;
            border-color: rgba(196, 43, 28, 0.45);
            color: #991b1b;
        }}

        /* Vue Liste */
        .grid.list-view {{
            display: flex;
            flex-direction: column;
            gap: 0.45rem;
        }}
        .grid.list-view .item-card {{
            flex-direction: row;
            justify-content: space-between;
            padding: 0.65rem 1rem;
        }}
        .grid.list-view .item-card:hover {{ transform: none; }}
        .grid.list-view .item-check {{
            position: static;
            flex-shrink: 0;
        }}
        .grid.list-view .item-main {{
            flex-direction: row;
            gap: 0.85rem;
            flex: 1;
        }}
        .grid.list-view .item-icon {{
            width: 1.8rem;
            height: 1.8rem;
            margin: 0;
            flex-shrink: 0;
        }}
        .grid.list-view .item-preview {{
            width: 2.25rem;
            height: 2.25rem;
            flex-shrink: 0;
        }}
        .grid.list-view .item-name {{ text-align: left; }}
        .grid.list-view .item-meta {{ width: auto; flex-shrink: 0; gap: 0.9rem; }}

        .empty-state {{
            text-align: center;
            padding: 3.5rem 1rem;
            color: var(--muted);
            background: #ffffff;
            border: 1px dashed var(--border-strong);
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-sm);
        }}

        /* Cartes Upload & Auth */
        .panel-card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 2rem;
            max-width: 640px;
            margin: 1.5rem auto;
            box-shadow: var(--shadow-card);
        }}
        .about-list {{
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            background: var(--surface);
            overflow: hidden;
        }}
        .about-row {{
            padding: 1rem 1.15rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            flex-wrap: wrap;
        }}
        .about-row + .about-row {{
            border-top: 1px solid var(--border);
        }}
        .about-label {{
            font-size: 0.85rem;
            color: var(--muted);
            font-weight: 500;
        }}
        .about-value {{
            font-size: 0.94rem;
            color: var(--text);
            font-weight: 600;
        }}
        .drop-zone {{
            border: 2px dashed var(--border-strong);
            border-radius: var(--radius-md);
            padding: 2.25rem 1.5rem;
            text-align: center;
            background: var(--surface);
            transition: border-color 0.15s, background 0.15s;
            cursor: pointer;
        }}
        .drop-zone.dragover {{
            border-color: var(--accent);
            background: rgba(0, 103, 192, 0.06);
        }}
        .file-list {{
            margin-top: 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 0.45rem;
            max-height: 220px;
            overflow-y: auto;
            text-align: left;
        }}
        .file-row {{
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            padding: 0.5rem 0.75rem;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 6px;
            font-size: 0.85rem;
        }}
        .progress-track {{
            background: #e5e7eb;
            height: 8px;
            border-radius: 999px;
            overflow: hidden;
        }}
        .progress-fill {{
            background: var(--accent);
            width: 0%;
            height: 100%;
            transition: width 0.15s linear;
        }}
        .status-msg {{
            margin-top: 1.25rem;
            padding: 1.15rem 1.25rem;
            border-radius: 10px;
            font-size: 0.92rem;
            text-align: left;
        }}
        .status-success {{ background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }}
        .status-error {{ background: #fef2f2; color: #991b1b; border: 1px solid #fecaca; }}
        .result-banner {{
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            gap: 0.65rem;
        }}
        .result-icon {{
            width: 64px;
            height: 64px;
            border-radius: 999px;
            display: flex;
            align-items: center;
            justify-content: center;
            animation: popIn 0.35s cubic-bezier(0.22, 1.2, 0.36, 1) forwards;
        }}
        .result-icon-ok {{
            background: #dcfce7;
            color: #16a34a;
            border: 2px solid #86efac;
            box-shadow: 0 8px 24px rgba(22, 163, 74, 0.18);
        }}
        .result-icon-err {{
            background: #fee2e2;
            color: #dc2626;
            border: 2px solid #fca5a5;
            box-shadow: 0 8px 22px rgba(220, 38, 38, 0.16);
            animation: shakeX 0.4s ease;
        }}
        .check-path {{
            stroke-dasharray: 48;
            stroke-dashoffset: 48;
            animation: drawCheck 0.4s 0.12s ease-out forwards;
        }}
        @keyframes popIn {{
            0% {{ transform: scale(0.5); opacity: 0; }}
            100% {{ transform: scale(1); opacity: 1; }}
        }}
        @keyframes drawCheck {{
            to {{ stroke-dashoffset: 0; }}
        }}
        @keyframes shakeX {{
            0%, 100% {{ transform: translateX(0); }}
            25% {{ transform: translateX(-6px); }}
            50% {{ transform: translateX(6px); }}
            75% {{ transform: translateX(-4px); }}
        }}

        /* Modales Windows 11 Pro */
        dialog {{
            background: #ffffff;
            color: var(--text);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 1.5rem;
            max-width: 520px;
            width: 92%;
            box-shadow: var(--shadow-dialog);
        }}
        dialog::backdrop {{
            background: rgba(15, 23, 42, 0.32);
            backdrop-filter: blur(4px);
        }}
        .url-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            background: var(--surface);
            border: 1px solid var(--border);
            padding: 0.6rem 0.8rem;
            border-radius: var(--radius-sm);
            margin-top: 0.6rem;
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 0.84rem;
            word-break: break-all;
        }}
        footer {{
            text-align: center;
            padding: 1rem;
            color: var(--muted);
            font-size: 0.78rem;
            background: rgba(255, 255, 255, 0.65);
            border-top: 1px solid var(--border);
        }}

        /* Impression propre du code QR */
        @media print {{
            body {{
                background: #ffffff !important;
                color: #000000 !important;
            }}
            #sendray-splash, header, main, footer, dialog:not([open]), .no-print {{
                display: none !important;
            }}
            dialog#network-dialog[open] {{
                position: static !important;
                display: block !important;
                width: 100% !important;
                max-width: 100% !important;
                border: none !important;
                box-shadow: none !important;
                background: #ffffff !important;
                color: #000000 !important;
                margin: 2rem auto !important;
                padding: 0 !important;
                text-align: center !important;
            }}
            #qr-preview-img {{
                width: 280px !important;
                height: 280px !important;
                border: 1px solid #cbd5e1 !important;
            }}
            #qr-preview-label {{
                color: #000000 !important;
                font-size: 1.1rem !important;
                font-weight: 700 !important;
            }}
        }}
    </style>
</head>
<body>
    <div id="sendray-splash" aria-hidden="true">
        <div class="splash-word">{splash_letters}</div>
    </div>
    <script>
    (() => {{
        const splash = document.getElementById('sendray-splash');
        if (!splash) return;
        const key = 'sendray_splash_{boot_id}';
        try {{
            if (sessionStorage.getItem(key) === '1') {{
                splash.style.display = 'none';
                return;
            }}
            sessionStorage.setItem(key, '1');
        }} catch {{}}
        setTimeout(() => {{
            splash.classList.add('fade-out');
            setTimeout(() => splash.remove(), 460);
        }}, {splash_duration_ms});
    }})();
    </script>
    <header>
        <div class="brand">
            <a href="/" class="logo">{title}</a>
            {badges}
        </div>
        <div class="nav-links">
            {nav_links}
        </div>
    </header>
    <main>
        {content}
    </main>
    <footer>{title} &bull; Serveur de partage de fichiers local</footer>
    {dialogs}
</body>
</html>
"""


def _render_base(
    *,
    page_title: str,
    brand_title: str,
    badges: str,
    nav_links: str,
    content: str,
    dialogs: str,
    boot_id: str = "boot",
) -> str:
    word = brand_title or "SendRay"
    splash_letters = "".join(
        f'<span class="splash-char" style="--i:{idx}">{html_utils.escape(ch)}</span>'
        for idx, ch in enumerate(word)
    )
    splash_duration_ms = max(1, len(word) - 1) * 210 + 480 + 1000
    return BASE_HTML.format(
        page_title=html_utils.escape(page_title),
        title=html_utils.escape(word),
        splash_letters=splash_letters,
        splash_duration_ms=splash_duration_ms,
        boot_id=html_utils.escape(boot_id, quote=True),
        badges=badges,
        nav_links=nav_links,
        content=content,
        dialogs=dialogs,
    )


def build_header_badges(read_only: bool, pin_enabled: bool) -> str:
    parts = []
    if read_only:
        parts.append('<span class="badge badge-warn">Lecture seule</span>')
    if pin_enabled:
        parts.append('<span class="badge badge-lock">Protégé par PIN</span>')
    return "".join(parts)


def build_nav_links(
    *,
    read_only: bool,
    pin_enabled: bool,
    current_dir_query: str = "",
    show_network_btn: bool = True,
) -> str:
    links = [f'<a href="/" class="btn btn-outline">{ICON_HOME}<span>Accueil</span></a>']
    if show_network_btn:
        links.append(
            f'<button type="button" class="btn btn-outline" id="btn-network">{ICON_QR}<span>QR</span></button>'
        )
    if not read_only:
        links.append(
            f'<a href="/upload{html_utils.escape(current_dir_query, quote=True)}" class="btn btn-primary">{ICON_UPLOAD}<span>Téléverser</span></a>'
        )
    if pin_enabled:
        links.append(f'<a href="/logout" class="btn btn-outline btn-sm">{ICON_LOGOUT}<span>Déconnexion</span></a>')
    links.append(
        f'<a href="/about" class="btn btn-outline btn-sm" id="btn-about" title="À propos" aria-label="À propos">{ICON_MORE_VERT}</a>'
    )
    return "".join(links)


def build_network_dialog(urls: list[str]) -> str:
    primary_url = urls[0] if urls else ""
    qr_src = f"/_sharetik/qr.svg?url={urllib.parse.quote(primary_url, safe='')}" if primary_url else "/_sharetik/qr.svg"
    rows = "".join(
        f'''<div class="url-row no-print">
                <span>{html_utils.escape(u)}</span>
                <div style="display:flex; gap:0.4rem; flex-shrink:0;">
                    <button type="button" class="btn btn-outline btn-sm qr-select-btn" data-url="{html_utils.escape(u, quote=True)}">{ICON_QR}<span>QR</span></button>
                    <button type="button" class="btn btn-outline btn-sm copy-url-btn" data-url="{html_utils.escape(u, quote=True)}">{ICON_COPY}<span>Copier</span></button>
                </div>
            </div>'''
        for u in urls
    )
    return f"""
    <dialog id="network-dialog">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
            <h3 style="margin:0;">Connexion par Code QR</h3>
            <div class="no-print" style="display:flex; gap:0.45rem;">
                <button type="button" class="btn btn-primary btn-sm" id="btn-print-qr">{ICON_PRINTER}<span>Imprimer</span></button>
                <button type="button" class="btn btn-outline btn-sm" id="close-network-dialog">Fermer</button>
            </div>
        </div>
        <p style="margin:0 0 0.9rem; color:var(--muted); font-size:0.88rem;">
            Scannez ce code QR avec votre téléphone (même réseau Wi-Fi / LAN) pour accéder directement aux fichiers :
        </p>
        <div style="display:flex; flex-direction:column; align-items:center; gap:0.65rem; margin-bottom:1rem;">
            <img id="qr-preview-img" src="{html_utils.escape(qr_src, quote=True)}" alt="Code QR"
                 style="width:210px; height:210px; border-radius:10px; background:#fff; padding:0.45rem; border:1px solid var(--border-strong); box-shadow:var(--shadow-sm);">
            <div id="qr-preview-label" style="font-family:ui-monospace,monospace; font-size:0.88rem; color:var(--accent);">
                {html_utils.escape(primary_url)}
            </div>
        </div>
        {rows or '<p class="no-print" style="color:var(--muted);">Aucune interface réseau LAN détectée.</p>'}
    </dialog>
    <script>
    (() => {{
        const dlg = document.getElementById('network-dialog');
        const btn = document.getElementById('btn-network');
        const closeBtn = document.getElementById('close-network-dialog');
        const printBtn = document.getElementById('btn-print-qr');
        const qrImg = document.getElementById('qr-preview-img');
        const qrLabel = document.getElementById('qr-preview-label');
        if (btn && dlg) btn.addEventListener('click', () => dlg.showModal());
        if (closeBtn && dlg) closeBtn.addEventListener('click', () => dlg.close());
        if (printBtn) printBtn.addEventListener('click', () => window.print());
        document.querySelectorAll('.qr-select-btn').forEach(b => {{
            b.addEventListener('click', () => {{
                const url = b.getAttribute('data-url');
                if (qrImg) qrImg.src = '/_sharetik/qr.svg?url=' + encodeURIComponent(url);
                if (qrLabel) qrLabel.textContent = url;
            }});
        }});
        document.querySelectorAll('.copy-url-btn').forEach(b => {{
            b.addEventListener('click', async () => {{
                const url = b.getAttribute('data-url');
                const label = b.querySelector('span');
                try {{
                    await navigator.clipboard.writeText(url);
                    if (label) label.textContent = 'Copié !';
                    setTimeout(() => {{ if (label) label.textContent = 'Copier'; }}, 1500);
                }} catch {{}}
            }});
        }});
    }})();
    </script>
    """


def build_move_dialog(current_rel_url: str) -> str:
    return f"""
    <dialog id="move-dialog">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
            <h3 style="margin:0;">Déplacer vers un dossier</h3>
            <button type="button" class="btn btn-outline btn-sm" id="close-move-dialog">Fermer</button>
        </div>
        <p id="move-summary" style="margin:0 0 0.9rem; color:var(--muted); font-size:0.88rem;"></p>
        <label for="move-dest-select" style="display:block; margin-bottom:0.4rem; font-size:0.85rem; color:var(--muted);">
            Dossier de destination :
        </label>
        <select id="move-dest-select" class="select" style="width:100%; margin-bottom:1rem;"></select>
        <div id="move-error" class="status-msg status-error" style="display:none; margin-bottom:1rem;"></div>
        <div style="display:flex; justify-content:flex-end; gap:0.6rem;">
            <button type="button" class="btn btn-outline btn-sm" id="cancel-move-btn">Annuler</button>
            <button type="button" class="btn btn-primary btn-sm" id="confirm-move-btn">{ICON_MOVE}<span>Déplacer ici</span></button>
        </div>
    </dialog>
    <script>
    (() => {{
        const moveDlg = document.getElementById('move-dialog');
        if (!moveDlg) return;
        const closeBtn = document.getElementById('close-move-dialog');
        const cancelBtn = document.getElementById('cancel-move-btn');
        const confirmBtn = document.getElementById('confirm-move-btn');
        const destSelect = document.getElementById('move-dest-select');
        const summary = document.getElementById('move-summary');
        const errBox = document.getElementById('move-error');
        let pendingItems = [];

        async function openMoveModal(items) {{
            if (!items || items.length === 0) return;
            pendingItems = items;
            errBox.style.display = 'none';
            summary.textContent = items.length === 1
                ? `Élément à déplacer : ${{items[0]}}`
                : `${{items.length}} éléments sélectionnés à déplacer`;
            destSelect.innerHTML = '<option value="">Chargement des dossiers...</option>';
            moveDlg.showModal();
            try {{
                const res = await fetch('/_sharetik/folders');
                const data = await res.json();
                destSelect.innerHTML = '';
                (data.folders || []).forEach(f => {{
                    const opt = document.createElement('option');
                    opt.value = f.path;
                    opt.textContent = f.label;
                    destSelect.appendChild(opt);
                }});
            }} catch {{
                errBox.textContent = 'Impossible de charger la liste des dossiers.';
                errBox.style.display = 'block';
            }}
        }}

        window.__openMoveModal = openMoveModal;
        if (closeBtn) closeBtn.addEventListener('click', () => moveDlg.close());
        if (cancelBtn) cancelBtn.addEventListener('click', () => moveDlg.close());

        if (confirmBtn) {{
            confirmBtn.addEventListener('click', async () => {{
                errBox.style.display = 'none';
                confirmBtn.disabled = true;
                try {{
                    const res = await fetch('/move', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            dir: {json.dumps(current_rel_url)},
                            items: pendingItems,
                            destination: destSelect.value
                        }})
                    }});
                    const data = await res.json();
                    if (res.ok && data.ok) {{
                        window.location.reload();
                    }} else {{
                        errBox.textContent = data.error || 'Échec du déplacement.';
                        errBox.style.display = 'block';
                    }}
                }} catch {{
                    errBox.textContent = 'Erreur réseau lors du déplacement.';
                    errBox.style.display = 'block';
                }} finally {{
                    confirmBtn.disabled = false;
                }}
            }});
        }}
    }})();
    </script>
    """


def build_folder_download_dialog() -> str:
    return """
    <dialog id="folder-dl-dialog">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
            <h3 id="folder-dl-title" style="margin:0;">Téléchargement du dossier</h3>
            <button type="button" class="btn btn-outline btn-sm" id="close-folder-dl">Fermer</button>
        </div>
        <div id="folder-dl-progress-wrap">
            <p id="folder-dl-status" style="margin:0 0 0.75rem; color:var(--muted); font-size:0.9rem;">
                Préparation des fichiers...
            </p>
            <div class="progress-track" style="margin-bottom:1rem;">
                <div id="folder-dl-bar" class="progress-fill"></div>
            </div>
            <div style="display:flex; justify-content:flex-end;">
                <button type="button" class="btn btn-outline btn-sm" id="cancel-folder-dl">Annuler</button>
            </div>
        </div>
        <div id="folder-dl-result"></div>
    </dialog>
    <script>
    (() => {
        const dlg = document.getElementById('folder-dl-dialog');
        if (!dlg) return;
        const closeBtn = document.getElementById('close-folder-dl');
        const cancelBtn = document.getElementById('cancel-folder-dl');
        const titleEl = document.getElementById('folder-dl-title');
        const progWrap = document.getElementById('folder-dl-progress-wrap');
        const statusEl = document.getElementById('folder-dl-status');
        const barEl = document.getElementById('folder-dl-bar');
        const resultEl = document.getElementById('folder-dl-result');
        let abortCtrl = null;

        function escapeHtml(s) {
            return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
        }

        if (closeBtn) closeBtn.addEventListener('click', () => {
            if (abortCtrl) abortCtrl.abort();
            dlg.close();
        });
        if (cancelBtn) cancelBtn.addEventListener('click', () => {
            if (abortCtrl) abortCtrl.abort();
            dlg.close();
        });

        async function getSubDir(rootHandle, parts) {
            let cur = rootHandle;
            for (const part of parts) {
                if (!part) continue;
                cur = await cur.getDirectoryHandle(part, { create: true });
            }
            return cur;
        }

        window.__downloadFolder = async (dirRel, folderHref) => {
            if (typeof window.showDirectoryPicker === 'function') {
                let pickedHandle = null;
                try {
                    pickedHandle = await window.showDirectoryPicker({ mode: 'readwrite' });
                } catch (err) {
                    if (err && err.name === 'AbortError') return;
                    // Fallback si contexte non sécurisé (HTTP LAN) : téléchargement archive .zip
                    window.location.href = folderHref + '?zip=1';
                    return;
                }

                abortCtrl = new AbortController();
                progWrap.style.display = 'block';
                resultEl.innerHTML = '';
                barEl.style.width = '0%';
                statusEl.textContent = 'Lecture du contenu du dossier...';
                titleEl.textContent = 'Téléchargement du dossier';
                dlg.showModal();

                try {
                    const treeRes = await fetch('/_sharetik/tree?dir=' + encodeURIComponent(dirRel), {
                        signal: abortCtrl.signal
                    });
                    const tree = await treeRes.json();
                    if (!treeRes.ok || !tree.ok) {
                        throw new Error(tree.error || 'Impossible de lire le dossier.');
                    }

                    const destRoot = await pickedHandle.getDirectoryHandle(tree.folder_name, { create: true });
                    for (const sub of (tree.dirs || [])) {
                        await getSubDir(destRoot, sub.split('/'));
                    }

                    const files = tree.files || [];
                    const total = files.length;
                    titleEl.textContent = `Téléchargement : ${tree.folder_name}`;

                    for (let i = 0; i < total; i++) {
                        if (abortCtrl.signal.aborted) return;
                        const f = files[i];
                        statusEl.textContent = `Fichier ${i + 1} / ${total} : ${f.rel_path}`;
                        const parts = f.rel_path.split('/');
                        const fileName = parts.pop();
                        const parentHandle = await getSubDir(destRoot, parts);
                        const fileHandle = await parentHandle.getFileHandle(fileName, { create: true });
                        const writable = await fileHandle.createWritable();
                        try {
                            const fileRes = await fetch(f.url, { signal: abortCtrl.signal });
                            if (!fileRes.ok) throw new Error(`Erreur HTTP ${fileRes.status} sur ${f.rel_path}`);
                            if (fileRes.body && fileRes.body.pipeTo) {
                                await fileRes.body.pipeTo(writable);
                            } else {
                                await writable.write(await fileRes.blob());
                                await writable.close();
                            }
                        } catch (writeErr) {
                            try { await writable.abort(); } catch {}
                            throw writeErr;
                        }
                        barEl.style.width = Math.round(((i + 1) / Math.max(1, total)) * 100) + '%';
                    }

                    barEl.style.width = '100%';
                    progWrap.style.display = 'none';
                    resultEl.innerHTML = `
                        <div class="result-banner" style="padding:1rem 0.25rem;">
                            <div class="result-icon result-icon-ok" style="width:68px; height:68px;" aria-hidden="true">
                                <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">
                                    <path class="check-path" d="M5 13l4 4L19 7"/>
                                </svg>
                            </div>
                            <div style="font-size:1.05rem; font-weight:700; color:#15803d;">
                                Dossier « ${escapeHtml(tree.folder_name)} » enregistré (${total} fichier${total > 1 ? 's' : ''}) !
                            </div>
                            <button type="button" class="btn btn-primary btn-sm" id="ok-folder-dl">OK</button>
                        </div>`;
                    const okBtn = document.getElementById('ok-folder-dl');
                    if (okBtn) okBtn.addEventListener('click', () => dlg.close());
                } catch (err) {
                    if (err && err.name === 'AbortError') return;
                    progWrap.style.display = 'none';
                    resultEl.innerHTML = `
                        <div class="status-msg status-error result-banner">
                            <div class="result-icon result-icon-err" aria-hidden="true">
                                <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round">
                                    <path d="M18 6 6 18M6 6l12 12"/>
                                </svg>
                            </div>
                            <div style="font-weight:700; color:#991b1b;">Échec du téléchargement du dossier</div>
                            <div style="font-size:0.86rem;">${escapeHtml(err && err.message ? err.message : 'Erreur inconnue')}</div>
                        </div>`;
                } finally {
                    abortCtrl = null;
                }
                return;
            }

            // Navigateurs sans showDirectoryPicker : téléchargement archive .zip
            window.location.href = folderHref + '?zip=1';
        };
    })();
    </script>
    """


def build_delete_dialog(current_rel_url: str) -> str:
    return f"""
    <dialog id="delete-dialog">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
            <h3 style="margin:0; color:var(--danger);">Confirmer la suppression</h3>
            <button type="button" class="btn btn-outline btn-sm" id="close-delete-dialog">Fermer</button>
        </div>
        <p id="delete-summary" style="margin:0 0 0.5rem; font-size:0.92rem;"></p>
        <p style="margin:0 0 1rem; color:var(--muted); font-size:0.84rem;">
            Cette action est définitive (les dossiers seront supprimés avec leur contenu).
        </p>
        <div id="delete-error" class="status-msg status-error" style="display:none; margin-bottom:1rem;"></div>
        <div style="display:flex; justify-content:flex-end; gap:0.6rem;">
            <button type="button" class="btn btn-outline btn-sm" id="cancel-delete-btn">Annuler</button>
            <button type="button" class="btn btn-danger btn-sm" id="confirm-delete-btn">{ICON_TRASH}<span>Supprimer</span></button>
        </div>
    </dialog>
    <script>
    (() => {{
        const delDlg = document.getElementById('delete-dialog');
        if (!delDlg) return;
        const closeBtn = document.getElementById('close-delete-dialog');
        const cancelBtn = document.getElementById('cancel-delete-btn');
        const confirmBtn = document.getElementById('confirm-delete-btn');
        const summary = document.getElementById('delete-summary');
        const errBox = document.getElementById('delete-error');
        let pendingItems = [];

        function openDeleteModal(items) {{
            if (!items || items.length === 0) return;
            pendingItems = items;
            errBox.style.display = 'none';
            summary.textContent = items.length === 1
                ? `Voulez-vous vraiment supprimer « ${{items[0]}} » ?`
                : `Voulez-vous vraiment supprimer les ${{items.length}} éléments sélectionnés ?`;
            delDlg.showModal();
        }}

        window.__openDeleteModal = openDeleteModal;
        if (closeBtn) closeBtn.addEventListener('click', () => delDlg.close());
        if (cancelBtn) cancelBtn.addEventListener('click', () => delDlg.close());

        if (confirmBtn) {{
            confirmBtn.addEventListener('click', async () => {{
                errBox.style.display = 'none';
                confirmBtn.disabled = true;
                try {{
                    const res = await fetch('/delete', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            dir: {json.dumps(current_rel_url)},
                            items: pendingItems
                        }})
                    }});
                    const data = await res.json();
                    if (res.ok && data.ok) {{
                        window.location.reload();
                    }} else {{
                        errBox.textContent = data.error || 'Échec de la suppression.';
                        errBox.style.display = 'block';
                    }}
                }} catch {{
                    errBox.textContent = 'Erreur réseau lors de la suppression.';
                    errBox.style.display = 'block';
                }} finally {{
                    confirmBtn.disabled = false;
                }}
            }});
        }}
    }})();
    </script>
    """


def render_directory_page(
    *,
    title: str,
    breadcrumbs_html: str,
    items_html: str,
    current_rel_url: str,
    sort_by: str,
    sort_order: str,
    read_only: bool,
    pin_enabled: bool,
    lan_urls: list[str],
    item_count: int,
    boot_id: str = "boot",
) -> str:
    dir_query = f"?dir={current_rel_url}" if current_rel_url else ""
    mkdir_btn = (
        f'<button type="button" class="btn btn-outline btn-sm" id="btn-mkdir">{ICON_FOLDER_PLUS}<span>Nouveau dossier</span></button>'
        if not read_only else ""
    )
    select_all_btn = (
        f'<button type="button" class="btn btn-outline btn-sm" id="btn-select-all">{ICON_CHECK_ALL}<span>Tout sélectionner</span></button>'
        if item_count > 0 else ""
    )
    download_selected_btn = (
        f'<button type="button" class="btn btn-primary btn-sm" id="btn-download-selected" style="display:none;">{ICON_DOWNLOAD}<span>Télécharger (0)</span></button>'
    )
    move_selected_btn = (
        f'<button type="button" class="btn btn-outline btn-sm" id="btn-move-selected" style="display:none;">{ICON_MOVE}<span>Déplacer (0)</span></button>'
        if not read_only else ""
    )
    delete_selected_btn = (
        f'<button type="button" class="btn btn-danger btn-sm" id="btn-delete-selected" style="display:none;">{ICON_TRASH}<span>Supprimer (0)</span></button>'
        if not read_only else ""
    )

    content = f"""
    <div class="breadcrumb">{breadcrumbs_html}</div>
    <div class="toolbar">
        <div class="search-wrap">
            <input type="text" class="input search-input" placeholder="Filtrer les {item_count} élément(s) de ce dossier...">
        </div>
        <div class="toolbar-actions">
            <select class="select" id="sort-select" aria-label="Trier les éléments">
                <option value="name:asc" {"selected" if (sort_by, sort_order) == ("name", "asc") else ""}>Nom (A-Z)</option>
                <option value="name:desc" {"selected" if (sort_by, sort_order) == ("name", "desc") else ""}>Nom (Z-A)</option>
                <option value="size:desc" {"selected" if (sort_by, sort_order) == ("size", "desc") else ""}>Taille (Plus grand)</option>
                <option value="size:asc" {"selected" if (sort_by, sort_order) == ("size", "asc") else ""}>Taille (Plus petit)</option>
                <option value="mtime:desc" {"selected" if (sort_by, sort_order) == ("mtime", "desc") else ""}>Date (Plus récent)</option>
                <option value="mtime:asc" {"selected" if (sort_by, sort_order) == ("mtime", "asc") else ""}>Date (Plus ancien)</option>
            </select>
            <button type="button" class="btn btn-outline btn-sm" id="btn-view-toggle">{ICON_LIST}<span>Vue liste</span></button>
            {select_all_btn}
            {mkdir_btn}
            {download_selected_btn}
            {move_selected_btn}
            {delete_selected_btn}
        </div>
    </div>
    {items_html}
    <script>
    (() => {{
        const searchInput = document.querySelector('.search-input');
        const grid = document.getElementById('items-grid');
        const viewBtn = document.getElementById('btn-view-toggle');
        const sortSelect = document.getElementById('sort-select');
        const mkdirBtn = document.getElementById('btn-mkdir');
        const selectAllBtn = document.getElementById('btn-select-all');
        const dlSelBtn = document.getElementById('btn-download-selected');
        const moveSelBtn = document.getElementById('btn-move-selected');
        const delSelBtn = document.getElementById('btn-delete-selected');
        let lastCheckedIdx = null;

        if (searchInput && grid) {{
            searchInput.addEventListener('input', (e) => {{
                const term = e.target.value.toLowerCase();
                grid.querySelectorAll('.item-card').forEach(card => {{
                    const name = card.getAttribute('data-name') || '';
                    card.style.display = name.includes(term) ? '' : 'none';
                }});
            }});
        }}

        function setViewLabel(isList) {{
            if (!viewBtn) return;
            viewBtn.innerHTML = isList
                ? {json.dumps(ICON_GRID)} + '<span>Vue grille</span>'
                : {json.dumps(ICON_LIST)} + '<span>Vue liste</span>';
        }}

        if (grid && viewBtn) {{
            const saved = localStorage.getItem('sharetik_view');
            if (saved === 'list') {{
                grid.classList.add('list-view');
                setViewLabel(true);
            }}
            viewBtn.addEventListener('click', () => {{
                const isList = grid.classList.toggle('list-view');
                localStorage.setItem('sharetik_view', isList ? 'list' : 'grid');
                setViewLabel(isList);
            }});
        }}

        if (sortSelect) {{
            sortSelect.addEventListener('change', () => {{
                const [sort, order] = sortSelect.value.split(':');
                const url = new URL(window.location.href);
                url.searchParams.set('sort', sort);
                url.searchParams.set('order', order);
                window.location.href = url.toString();
            }});
        }}

        if (mkdirBtn) {{
            mkdirBtn.addEventListener('click', async () => {{
                const name = prompt('Nom du nouveau dossier :');
                if (!name || !name.trim()) return;
                try {{
                    const res = await fetch('/mkdir', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            dir: {json.dumps(current_rel_url)},
                            name: name.trim()
                        }})
                    }});
                    const data = await res.json();
                    if (res.ok && data.ok) {{
                        window.location.reload();
                    }} else {{
                        alert(data.error || 'Impossible de créer le dossier.');
                    }}
                }} catch {{
                    alert('Erreur réseau lors de la création du dossier.');
                }}
            }});
        }}

        // Sélection multiple (téléchargement et déplacement groupés + Shift+Clic)
        const allChecks = Array.from(document.querySelectorAll('.item-check'));

        function refreshSelection() {{
            const checked = allChecks.filter(cb => cb.checked);
            document.querySelectorAll('.item-card').forEach(c => {{
                const cb = c.querySelector('.item-check');
                c.classList.toggle('selected', Boolean(cb && cb.checked));
            }});

            const fileUrls = checked.map(cb => cb.getAttribute('data-dl')).filter(Boolean);
            if (dlSelBtn) {{
                if (fileUrls.length > 0) {{
                    dlSelBtn.style.display = 'inline-flex';
                    const lbl = dlSelBtn.querySelector('span');
                    if (lbl) lbl.textContent = `Télécharger (${{fileUrls.length}})`;
                }} else {{
                    dlSelBtn.style.display = 'none';
                }}
            }}

            if (moveSelBtn) {{
                if (checked.length > 0) {{
                    moveSelBtn.style.display = 'inline-flex';
                    const label = moveSelBtn.querySelector('span');
                    if (label) label.textContent = `Déplacer (${{checked.length}})`;
                }} else {{
                    moveSelBtn.style.display = 'none';
                }}
            }}

            if (delSelBtn) {{
                if (checked.length > 0) {{
                    delSelBtn.style.display = 'inline-flex';
                    const dlabel = delSelBtn.querySelector('span');
                    if (dlabel) dlabel.textContent = `Supprimer (${{checked.length}})`;
                }} else {{
                    delSelBtn.style.display = 'none';
                }}
            }}

            if (selectAllBtn) {{
                const visibleChecks = allChecks.filter(cb => cb.closest('.item-card').style.display !== 'none');
                const allSelected = visibleChecks.length > 0 && visibleChecks.every(cb => cb.checked);
                const sLbl = selectAllBtn.querySelector('span');
                if (sLbl) sLbl.textContent = allSelected ? 'Tout désélectionner' : 'Tout sélectionner';
            }}
        }}

        allChecks.forEach((cb, idx) => {{
            cb.addEventListener('click', (e) => {{
                if (e.shiftKey && lastCheckedIdx !== null) {{
                    const start = Math.min(lastCheckedIdx, idx);
                    const end = Math.max(lastCheckedIdx, idx);
                    for (let i = start; i <= end; i++) {{
                        if (allChecks[i].closest('.item-card').style.display !== 'none') {{
                            allChecks[i].checked = cb.checked;
                        }}
                    }}
                }}
                lastCheckedIdx = idx;
                refreshSelection();
            }});
        }});

        if (selectAllBtn) {{
            selectAllBtn.addEventListener('click', () => {{
                const visibleChecks = allChecks.filter(cb => cb.closest('.item-card').style.display !== 'none');
                const allSelected = visibleChecks.length > 0 && visibleChecks.every(cb => cb.checked);
                visibleChecks.forEach(cb => {{ cb.checked = !allSelected; }});
                refreshSelection();
            }});
        }}

        if (dlSelBtn) {{
            dlSelBtn.addEventListener('click', () => {{
                const urls = allChecks
                    .filter(cb => cb.checked)
                    .map(cb => cb.getAttribute('data-dl'))
                    .filter(Boolean);
                urls.forEach((url, i) => {{
                    setTimeout(() => {{
                        const a = document.createElement('a');
                        a.href = url;
                        a.download = '';
                        a.style.display = 'none';
                        document.body.appendChild(a);
                        a.click();
                        a.remove();
                    }}, i * 250);
                }});
            }});
        }}

        if (moveSelBtn) {{
            moveSelBtn.addEventListener('click', () => {{
                const items = allChecks
                    .filter(cb => cb.checked)
                    .map(cb => cb.getAttribute('data-item'))
                    .filter(Boolean);
                if (window.__openMoveModal) window.__openMoveModal(items);
            }});
        }}

        if (delSelBtn) {{
            delSelBtn.addEventListener('click', () => {{
                const items = allChecks
                    .filter(cb => cb.checked)
                    .map(cb => cb.getAttribute('data-item'))
                    .filter(Boolean);
                if (window.__openDeleteModal) window.__openDeleteModal(items);
            }});
        }}

        document.querySelectorAll('.move-one-btn').forEach(btn => {{
            btn.addEventListener('click', (e) => {{
                e.preventDefault();
                e.stopPropagation();
                const item = btn.getAttribute('data-item');
                if (item && window.__openMoveModal) window.__openMoveModal([item]);
            }});
        }});

        document.querySelectorAll('.delete-one-btn').forEach(btn => {{
            btn.addEventListener('click', (e) => {{
                e.preventDefault();
                e.stopPropagation();
                const item = btn.getAttribute('data-item');
                if (item && window.__openDeleteModal) window.__openDeleteModal([item]);
            }});
        }});

        document.querySelectorAll('.dl-folder-btn').forEach(btn => {{
            btn.addEventListener('click', (e) => {{
                e.preventDefault();
                e.stopPropagation();
                const dirRel = btn.getAttribute('data-dir') || '';
                const href = btn.getAttribute('data-href') || '/';
                if (window.__downloadFolder) window.__downloadFolder(dirRel, href);
            }});
        }});
    }})();
    </script>
    """

    dialogs = build_network_dialog(lan_urls) + build_folder_download_dialog() + (
        "" if read_only else build_move_dialog(current_rel_url) + build_delete_dialog(current_rel_url)
    )

    return _render_base(
        page_title=title,
        brand_title=title,
        badges=build_header_badges(read_only, pin_enabled),
        nav_links=build_nav_links(
            read_only=read_only,
            pin_enabled=pin_enabled,
            current_dir_query=dir_query,
        ),
        content=content,
        dialogs=dialogs,
        boot_id=boot_id,
    )


def render_upload_page(
    *,
    title: str,
    target_rel_display: str,
    target_dir_param: str,
    back_href: str,
    max_upload_label: str,
    read_only: bool,
    pin_enabled: bool,
    lan_urls: list[str],
    boot_id: str = "boot",
) -> str:
    upload_action = "/upload"
    if target_dir_param:
        upload_action = f"/upload?dir={target_dir_param}"

    content = f"""
    <div class="panel-card">
        <div id="upload-form-wrap">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:1rem;">
                <h2 style="margin:0;">Téléverser des fichiers</h2>
                <a href="{html_utils.escape(back_href, quote=True)}" class="btn btn-outline btn-sm">Retour au dossier</a>
            </div>
            <p style="color:var(--muted); margin:0 0 1.25rem; font-size:0.9rem;">
                Destination : <strong style="color:var(--text);">{html_utils.escape(target_rel_display)}</strong>
                &bull; Taille maximale : <strong>{html_utils.escape(max_upload_label)}</strong>
            </p>

            <div id="drop-zone" class="drop-zone">
                <div style="margin-bottom:0.75rem; color:var(--accent);">{ICON_UPLOAD}</div>
                <p style="margin:0 0 0.75rem; font-weight:600;">Glissez-déposez vos fichiers ici</p>
                <p style="margin:0 0 1rem; color:var(--muted); font-size:0.85rem;">ou</p>
                <label for="file-upload" class="btn btn-primary" style="cursor:pointer;">Choisir des fichiers</label>
                <input id="file-upload" type="file" multiple style="display:none;">
            </div>

            <div id="file-list" class="file-list"></div>

            <div style="margin-top:1.25rem; display:flex; gap:0.75rem; justify-content:center; flex-wrap:wrap;">
                <button id="upload-btn" type="button" class="btn btn-primary" disabled style="opacity:0.5;">{ICON_UPLOAD}<span>Démarrer l'envoi</span></button>
                <button id="clear-files-btn" type="button" class="btn btn-outline" style="display:none;">Vider la liste</button>
                <button id="cancel-btn" type="button" class="btn btn-outline" style="display:none;">Annuler</button>
            </div>

            <div id="progress-container" style="display:none; margin-top:1.5rem;">
                <div style="display:flex; justify-content:space-between; margin-bottom:0.4rem; font-size:0.82rem; color:var(--muted);">
                    <span id="progress-status">Préparation...</span>
                    <span id="progress-percent">0%</span>
                </div>
                <div class="progress-track">
                    <div id="progress-bar" class="progress-fill"></div>
                </div>
            </div>
        </div>

        <div id="upload-message"></div>
    </div>

    <script>
    (() => {{
        const formWrap = document.getElementById('upload-form-wrap');
        const dropZone = document.getElementById('drop-zone');
        const fileInput = document.getElementById('file-upload');
        const fileListDiv = document.getElementById('file-list');
        const uploadBtn = document.getElementById('upload-btn');
        const clearBtn = document.getElementById('clear-files-btn');
        const cancelBtn = document.getElementById('cancel-btn');
        const progContainer = document.getElementById('progress-container');
        const progBar = document.getElementById('progress-bar');
        const progStatus = document.getElementById('progress-status');
        const progPercent = document.getElementById('progress-percent');
        const msgDiv = document.getElementById('upload-message');

        let selectedFiles = [];
        let activeXhr = null;

        function fmtBytes(bytes) {{
            const units = ['o', 'Ko', 'Mo', 'Go', 'To'];
            let v = bytes;
            let i = 0;
            while (v >= 1024 && i < units.length - 1) {{ v /= 1024; i++; }}
            return i === 0 ? `${{v}} o` : `${{v.toFixed(1)}} ${{units[i]}}`;
        }}

        function escapeHtml(s) {{
            return s.replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
        }}

        function renderFileList() {{
            fileListDiv.innerHTML = '';
            if (selectedFiles.length === 0) {{
                uploadBtn.disabled = true;
                uploadBtn.style.opacity = '0.5';
                if (clearBtn) clearBtn.style.display = 'none';
                return;
            }}
            selectedFiles.forEach((f, idx) => {{
                const row = document.createElement('div');
                row.className = 'file-row';
                row.innerHTML = `
                    <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${{escapeHtml(f.name)}}</span>
                    <div style="display:flex; align-items:center; gap:0.6rem; flex-shrink:0;">
                        <span style="color:var(--muted);">${{fmtBytes(f.size)}}</span>
                        <button type="button" class="icon-btn remove-file-btn" data-idx="${{idx}}" title="Retirer" style="width:1.45rem; height:1.45rem;">&times;</button>
                    </div>`;
                fileListDiv.appendChild(row);
            }});
            fileListDiv.querySelectorAll('.remove-file-btn').forEach(btn => {{
                btn.addEventListener('click', () => {{
                    const i = parseInt(btn.getAttribute('data-idx'), 10);
                    selectedFiles.splice(i, 1);
                    renderFileList();
                }});
            }});
            uploadBtn.disabled = false;
            uploadBtn.style.opacity = '1';
            if (clearBtn) clearBtn.style.display = 'inline-flex';
        }}

        function addFiles(fileList) {{
            msgDiv.innerHTML = '';
            const incoming = Array.from(fileList || []);
            incoming.forEach(f => {{
                const exists = selectedFiles.some(
                    x => x.name === f.name && x.size === f.size && x.lastModified === f.lastModified
                );
                if (!exists) selectedFiles.push(f);
            }});
            renderFileList();
        }}

        fileInput.addEventListener('change', () => {{
            addFiles(fileInput.files);
            fileInput.value = '';
        }});

        if (clearBtn) {{
            clearBtn.addEventListener('click', () => {{
                selectedFiles = [];
                fileInput.value = '';
                renderFileList();
            }});
        }}

        dropZone.addEventListener('dragover', (e) => {{
            e.preventDefault();
            dropZone.classList.add('dragover');
        }});
        dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
        dropZone.addEventListener('drop', (e) => {{
            e.preventDefault();
            dropZone.classList.remove('dragover');
            if (e.dataTransfer && e.dataTransfer.files.length > 0) {{
                addFiles(e.dataTransfer.files);
            }}
        }});

        uploadBtn.addEventListener('click', () => {{
            if (selectedFiles.length === 0) return;

            uploadBtn.disabled = true;
            uploadBtn.style.opacity = '0.5';
            cancelBtn.style.display = 'inline-flex';
            progContainer.style.display = 'block';
            progBar.style.width = '0%';
            progPercent.textContent = '0%';
            progStatus.textContent = 'Envoi en cours...';
            msgDiv.innerHTML = '';

            const formData = new FormData();
            for (const f of selectedFiles) formData.append('file', f);

            const xhr = new XMLHttpRequest();
            activeXhr = xhr;
            const startedAt = Date.now();
            xhr.open('POST', {json.dumps(upload_action)}, true);

            xhr.upload.onprogress = (e) => {{
                if (!e.lengthComputable) return;
                const pct = Math.round((e.loaded / e.total) * 100);
                const elapsedSec = Math.max(0.1, (Date.now() - startedAt) / 1000);
                const speed = e.loaded / elapsedSec;
                progBar.style.width = pct + '%';
                progPercent.textContent = pct + '%';
                progStatus.textContent = `${{fmtBytes(e.loaded)}} / ${{fmtBytes(e.total)}} (${{fmtBytes(speed)}}/s)`;
            }};

            function finishUi() {{
                activeXhr = null;
                cancelBtn.style.display = 'none';
                uploadBtn.disabled = selectedFiles.length === 0;
                uploadBtn.style.opacity = uploadBtn.disabled ? '0.5' : '1';
            }}

            function showSuccessBanner(uploaded) {{
                if (formWrap) formWrap.style.display = 'none';
                const names = (uploaded || []).map(x => `<li>${{escapeHtml(x.filename)}} (${{fmtBytes(x.size)}})</li>`).join('');
                msgDiv.innerHTML = `
                    <div class="result-banner" style="padding:1.25rem 0.5rem;">
                        <div class="result-icon result-icon-ok" style="width:80px; height:80px;" aria-hidden="true">
                            <svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">
                                <path class="check-path" d="M5 13l4 4L19 7"/>
                            </svg>
                        </div>
                        <div style="font-size:1.25rem; font-weight:700; color:#15803d; margin-top:0.25rem;">
                            Envoi réussi (${{uploaded.length}} fichier${{uploaded.length > 1 ? 's' : ''}}) !
                        </div>
                        <ul style="margin:0.4rem 0; padding-left:1.25rem; text-align:left; color:#166534; font-size:0.9rem;">${{names}}</ul>
                        <div id="redirect-countdown" style="font-size:0.88rem; color:var(--muted);">
                            Retour à l'accueil dans 2s...
                        </div>
                    </div>`;
                let sec = 2;
                const cdEl = document.getElementById('redirect-countdown');
                const timer = setInterval(() => {{
                    sec -= 1;
                    if (sec <= 0) {{
                        clearInterval(timer);
                        window.location.href = '/';
                    }} else if (cdEl) {{
                        cdEl.textContent = `Retour à l'accueil dans ${{sec}}s...`;
                    }}
                }}, 900);
            }}

            function showErrorBanner(titleText, detailText) {{
                msgDiv.innerHTML = `
                    <div class="status-msg status-error result-banner">
                        <div class="result-icon result-icon-err" aria-hidden="true">
                            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round">
                                <path d="M18 6 6 18M6 6l12 12"/>
                            </svg>
                        </div>
                        <div style="font-size:1.05rem; font-weight:700; color:#991b1b;">${{escapeHtml(titleText)}}</div>
                        <div style="font-size:0.88rem;">${{escapeHtml(detailText)}}</div>
                    </div>`;
            }}

            xhr.onload = () => {{
                finishUi();
                let data = null;
                try {{ data = JSON.parse(xhr.responseText); }} catch {{}}
                if (xhr.status >= 200 && xhr.status < 300 && data && data.ok) {{
                    selectedFiles = [];
                    fileInput.value = '';
                    renderFileList();
                    showSuccessBanner(data.uploaded || []);
                }} else {{
                    const errText = (data && data.error) ? data.error : `Réponse serveur : statut ${{xhr.status}}`;
                    showErrorBanner("Échec de l'envoi", errText);
                }}
            }};

            xhr.onerror = () => {{
                finishUi();
                showErrorBanner("Erreur réseau", "Impossible de joindre le serveur pendant le téléversement.");
            }};

            xhr.onabort = () => {{
                finishUi();
                progContainer.style.display = 'none';
                showErrorBanner("Envoi annulé", "Le transfert a été interrompu.");
            }};

            xhr.send(formData);
        }});

        cancelBtn.addEventListener('click', () => {{
            if (activeXhr) activeXhr.abort();
        }});
    }})();
    </script>
    """

    return _render_base(
        page_title=f"{title} — Téléversement",
        brand_title=title,
        badges=build_header_badges(read_only, pin_enabled),
        nav_links=build_nav_links(
            read_only=read_only,
            pin_enabled=pin_enabled,
            show_network_btn=True,
        ),
        content=content,
        dialogs=build_network_dialog(lan_urls),
        boot_id=boot_id,
    )


def render_about_page(
    *,
    title: str,
    read_only: bool,
    pin_enabled: bool,
    lan_urls: list[str],
    boot_id: str = "boot",
) -> str:
    content = f"""
    <div class="panel-card" style="max-width:600px;">
        <div style="display:flex; align-items:center; gap:0.85rem; margin-bottom:1.5rem;">
            <a href="/" class="btn btn-outline btn-sm">{ICON_ARROW_LEFT}<span>Retour</span></a>
            <h2 style="margin:0; font-size:1.25rem; font-weight:600;">À propos de {html_utils.escape(title)}</h2>
        </div>

        <div class="about-list">
            <div class="about-row">
                <span class="about-label">Développement</span>
                <span class="about-value" style="text-align:right;">
                    Club scientifique « Techno Space » &mdash; Université Joseph Kasa-Vubu
                </span>
            </div>
            <div class="about-row">
                <span class="about-label">Auteur de l'idée</span>
                <span class="about-value">Raymond MATIDUKA</span>
            </div>
            <div class="about-row">
                <span class="about-label">Code source</span>
                <a href="https://wa.me/243896706412" target="_blank" rel="noopener noreferrer"
                   class="btn btn-sm" style="background:#16a34a; color:#ffffff; font-weight:600;">
                    {ICON_WHATSAPP}
                    <span>WhatsApp : 0896706412</span>
                </a>
            </div>
        </div>
    </div>
    """

    return _render_base(
        page_title=f"{title} — À propos",
        brand_title=title,
        badges=build_header_badges(read_only, pin_enabled),
        nav_links=build_nav_links(
            read_only=read_only,
            pin_enabled=pin_enabled,
            show_network_btn=True,
        ),
        content=content,
        dialogs=build_network_dialog(lan_urls),
        boot_id=boot_id,
    )


def render_login_page(*, title: str, next_url: str, error: str = "", boot_id: str = "boot") -> str:
    err_html = f'<div class="status-msg status-error">{html_utils.escape(error)}</div>' if error else ""
    content = f"""
    <div class="panel-card" style="max-width:420px;">
        <h2 style="margin-top:0;">Code PIN requis</h2>
        <p style="color:var(--muted); font-size:0.9rem;">Saisissez le code PIN d'accès pour parcourir ou envoyer des fichiers.</p>
        {err_html}
        <form method="POST" action="/login" style="margin-top:1.25rem; display:flex; flex-direction:column; gap:1rem;">
            <input type="hidden" name="next" value="{html_utils.escape(next_url, quote=True)}">
            <input type="password" name="pin" class="input" placeholder="Code PIN" autofocus required>
            <button type="submit" class="btn btn-primary">Déverrouiller</button>
        </form>
    </div>
    """
    return _render_base(
        page_title=f"{title} — Connexion",
        brand_title=title,
        badges='<span class="badge badge-lock">Protégé par PIN</span>',
        nav_links="",
        content=content,
        dialogs="",
        boot_id=boot_id,
    )
