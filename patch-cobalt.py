#!/usr/bin/env python3
from pathlib import Path

path = Path("/src/cobalt/api/src/processing/services/youtube.js")
text = path.read_text(encoding="utf-8")

# 1) Força sessão POT sempre que YOUTUBE_SESSION_SERVER estiver configurado.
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

text = text[:start] + replacement + text[end:]

# 2) Diagnóstico seguro de exceções de getBasicInfo().
old_catch = '''    } catch (e) {
        if (e?.info) {
            let errorInfo;
            try { errorInfo = JSON.parse(e?.info); } catch {}

            if (errorInfo?.reason === "This video is private") {
                return { error: "content.video.private" };
            }
            if (["INVALID_ARGUMENT", "UNAUTHENTICATED"].includes(errorInfo?.error?.status)) {
                return { error: "youtube.api_error" };
            }
        }

        if (e?.message === "This video is unavailable") {
            return { error: "content.video.unavailable" };
        }

        return { error: "fetch.fail" };
    }'''

new_catch = '''    } catch (e) {
        let errorInfo;
        if (e?.info) {
            try { errorInfo = JSON.parse(e?.info); } catch {}
        }

        console.warn(
            "[cintra][youtube][getBasicInfo-error]",
            JSON.stringify({
                videoId: o.id,
                client: innertubeClient,
                useSession: Boolean(useSession),
                message: typeof e?.message === "string" ? e.message.slice(0, 240) : undefined,
                status: errorInfo?.error?.status,
                reason: typeof errorInfo?.reason === "string"
                    ? errorInfo.reason.slice(0, 240)
                    : undefined,
            })
        );

        if (errorInfo?.reason === "This video is private") {
            return { error: "content.video.private" };
        }
        if (["INVALID_ARGUMENT", "UNAUTHENTICATED"].includes(errorInfo?.error?.status)) {
            return { error: "youtube.api_error" };
        }

        if (e?.message === "This video is unavailable") {
            return { error: "content.video.unavailable" };
        }

        return { error: "fetch.fail" };
    }'''

if old_catch not in text:
    raise SystemExit("ERRO: bloco getBasicInfo/catch esperado não encontrado no Cobalt 11.7.1.")

text = text.replace(old_catch, new_catch, 1)

# 3) Diagnóstico de playability_status sem registrar tokens/cookies/URLs.
needle = '''    const playability = info.playability_status;
    const basicInfo = info.basic_info;

    switch (playability.status) {'''

replacement_playability = '''    const playability = info.playability_status;
    const basicInfo = info.basic_info;

    if (playability?.status !== "OK") {
        console.warn(
            "[cintra][youtube][playability]",
            JSON.stringify({
                videoId: o.id,
                client: innertubeClient,
                useSession: Boolean(useSession),
                status: playability?.status,
                reason: typeof playability?.reason === "string"
                    ? playability.reason.slice(0, 240)
                    : undefined,
                errorReason: typeof playability?.error_screen?.reason?.text === "string"
                    ? playability.error_screen.reason.text.slice(0, 240)
                    : undefined,
                subreason: typeof playability?.error_screen?.subreason?.text === "string"
                    ? playability.error_screen.subreason.text.slice(0, 240)
                    : undefined,
            })
        );
    }

    switch (playability.status) {'''

if needle not in text:
    raise SystemExit("ERRO: bloco playability esperado não encontrado no Cobalt 11.7.1.")

text = text.replace(needle, replacement_playability, 1)

path.write_text(text, encoding="utf-8")
print("OK: sessão POT forçada + diagnóstico seguro de playability aplicado.")
