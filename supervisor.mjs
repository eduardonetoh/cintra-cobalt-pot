import { spawn } from "node:child_process";
import { once } from "node:events";

const potPort = String(process.env.POT_PORT || "4416");
const potUrl = `http://127.0.0.1:${potPort}`;
process.env.YOUTUBE_SESSION_SERVER ||= potUrl;
process.env.YOUTUBE_SESSION_INNERTUBE_CLIENT ||= "WEB_EMBEDDED";

function spawnNode(name, args, cwd) {
  console.log(`[cintra] iniciando ${name}: ${args.join(" ")} (cwd=${cwd})`);
  return spawn(process.execPath, args, {
    env: process.env,
    stdio: "inherit",
    cwd
  });
}

async function waitForPot(timeoutMs = 90000) {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    try {
      const r = await fetch(`${potUrl}/ping`, { signal: AbortSignal.timeout(3000), cache: "no-store" });
      if (r.ok) {
        const j = await r.json().catch(() => ({}));
        console.log(`[cintra] POT pronto (${j.version || "versão não informada"})`);
        return;
      }
    } catch {}
    await new Promise(r => setTimeout(r, 1000));
  }
  throw new Error("POT não ficou pronto dentro de 90 segundos.");
}

async function logIp() {
  try {
    const ip = await fetch("https://api.ipify.org", { signal: AbortSignal.timeout(5000), cache: "no-store" }).then(r => r.text());
    console.log(`[cintra] IP público compartilhado do container: ${ip.trim()}`);
  } catch (e) {
    console.warn(`[cintra] não foi possível consultar IP público: ${e?.message || e}`);
  }
}

const pot = spawnNode(
  "POT",
  ["/app/pot/build/main.js", "--port", potPort],
  "/app/pot"
);
let cobalt = null;
let stopping = false;

async function shutdown(signal="SIGTERM", exitCode=0) {
  if (stopping) return;
  stopping = true;
  if (cobalt?.exitCode === null) cobalt.kill(signal);
  if (pot.exitCode === null) pot.kill(signal);
  setTimeout(() => process.exit(exitCode), 8000).unref();
  await Promise.allSettled([cobalt ? once(cobalt, "exit") : Promise.resolve(), once(pot, "exit")]);
  process.exit(exitCode);
}

for (const sig of ["SIGTERM","SIGINT"]) process.on(sig, () => shutdown(sig, 0));

try {
  await waitForPot();
  await logIp();
  console.log(`[cintra] YOUTUBE_SESSION_SERVER=${process.env.YOUTUBE_SESSION_SERVER}`);
  cobalt = spawnNode(
    "Cobalt",
    ["/app/cobalt/src/cobalt"],
    "/app/cobalt"
  );

  pot.on("exit", (code, signal) => {
    if (!stopping) {
      console.error(`[cintra] POT encerrou inesperadamente code=${code} signal=${signal}`);
      shutdown("SIGTERM", 1);
    }
  });

  cobalt.on("exit", (code, signal) => {
    if (!stopping) {
      console.error(`[cintra] Cobalt encerrou code=${code} signal=${signal}`);
      shutdown("SIGTERM", code ?? 1);
    }
  });
} catch (e) {
  console.error(`[cintra] falha de inicialização: ${e?.stack || e}`);
  await shutdown("SIGTERM", 1);
}
