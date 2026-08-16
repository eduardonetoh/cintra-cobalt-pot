#!/usr/bin/env python3
from pathlib import Path
path = Path("/src/cobalt/api/src/processing/services/youtube.js")
text = path.read_text(encoding="utf-8")
start_marker = "    let useSession =\n        env.ytSessionServer && ("
end_marker = "\n\n    // we can get subtitles reliably only from the iOS client"
start = text.find(start_marker)
end = text.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("ERRO: lógica useSession esperada não encontrada no Cobalt 11.7.1.")
replacement = '''    /*
     * CINTRA IT: força poToken + visitor_data sempre que
     * YOUTUBE_SESSION_SERVER estiver configurado.
     */
    let useSession = Boolean(env.ytSessionServer);'''
patched = text[:start] + replacement + text[end:]
path.write_text(patched, encoding="utf-8")
print("OK: sessão YouTube forçada para todas as qualidades.")
