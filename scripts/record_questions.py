"""Tiny local web app for recording the spoken evaluation questions, one WAV per image.

    python scripts/record_questions.py --qa eval/qa.jsonl --images data/eval/images --out data/eval/audio
    # then open http://localhost:8090/

Standard library only, except --https (needs the `cryptography` package for its self-signed
certificate). Browsers allow the microphone only on https or localhost: record on this machine
at http://localhost:8090/, or pass --https and open the printed https://<LAN-IP>:8090/ on a phone
on the same Wi-Fi (accept the certificate warning once).

--qa is JSONL, one object per image with at least {"file": "<image>.jpg", "question": "..."};
With --review, "answer", "key_facts" and "note" are also shown under the question.
Each recording is saved as <image stem>.wav — 16 kHz, mono, 16-bit PCM, what /stt expects.
Keys: Space = record / stop, ← → = previous / next, P = play back.
"""
import argparse
import json
import mimetypes
import re
import socket
import ssl
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_UPLOAD = 20 * 1024 * 1024
NAME = re.compile(r"^[A-Za-z0-9_.-]+$")

PAGE = r"""<!doctype html>
<html lang="vi">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>XEye question recorder</title>
<style>
:root { --bg:#f6f5f2; --panel:#fff; --ink:#1d1d1f; --muted:#6b6b70; --line:#e2e0da;
        --accent:#c2410c; --ok:#15803d; --rec:#dc2626; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#141416; --panel:#1d1d20; --ink:#ececee; --muted:#9a9aa2; --line:#2e2e33;
          --accent:#fb923c; --ok:#4ade80; --rec:#f87171; } }
* { box-sizing:border-box }
body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.45 system-ui, sans-serif;
       display:grid; grid-template-columns:280px 1fr; height:100dvh }
nav { border-right:1px solid var(--line); overflow:auto; background:var(--panel) }
nav header { position:sticky; top:0; background:var(--panel); padding:12px 14px;
             border-bottom:1px solid var(--line); font-weight:600 }
nav header small { display:block; font-weight:400; color:var(--muted) }
nav button { all:unset; display:flex; gap:8px; width:100%; padding:7px 14px; cursor:pointer;
             font-size:13px; box-sizing:border-box }
nav button:hover { background:var(--bg) }
nav button[aria-current=true] { background:var(--bg); box-shadow:inset 3px 0 var(--accent) }
nav .n { color:var(--muted); width:2.2em; text-align:right; flex:none }
nav .q { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; flex:1 }
nav .s { flex:none; width:1em; color:var(--ok) }
main { overflow:auto; padding:8vh 28px 20px; display:flex; flex-direction:column; gap:16px }
.meta { color:var(--muted); font-size:13px }
.question { font-size:clamp(26px, 3.4vw, 40px); line-height:1.3; font-weight:650; max-width:32ch;
            padding:14px 18px; background:var(--panel); border:1px solid var(--line);
            border-left:4px solid var(--accent); border-radius:8px }
.controls { display:flex; gap:10px; align-items:center; flex-wrap:wrap }
.controls button { font:inherit; padding:9px 16px; border-radius:8px; border:1px solid var(--line);
                   background:var(--panel); color:var(--ink); cursor:pointer }
#rec { background:var(--accent); color:#fff; border-color:transparent; min-width:10em; font-weight:600 }
#rec.on { background:var(--rec) }
.meter { width:180px; height:8px; background:var(--line); border-radius:4px; overflow:hidden }
.meter i { display:block; height:100%; width:0; background:var(--ok); transition:width 60ms linear }
#status { color:var(--muted) } #status.err { color:var(--rec) }
.ref { display:grid; grid-template-columns:auto 1fr; gap:4px 14px; margin:0; max-width:70ch;
       padding:10px 14px; background:var(--panel); border:1px solid var(--line); border-radius:8px }
.ref[hidden] { display:none }
.ref dt { color:var(--muted); font-size:13px } .ref dd { margin:0 }
.ref .fact { display:inline-block; padding:0 6px; margin:0 4px 2px 0; border-radius:4px;
             background:var(--bg); border:1px solid var(--line); font-size:13px }
kbd { font:12px ui-monospace, monospace; border:1px solid var(--line); border-radius:4px; padding:1px 5px }
@media (max-width:720px) { body { grid-template-columns:1fr; grid-template-rows:30dvh 1fr }
  nav { border-right:0; border-bottom:1px solid var(--line) } main { padding:16px } }
</style>
<nav><header>XEye questions <small id="count"></small></header><div id="list"></div></nav>
<main>
  <div class="meta" id="meta"></div>
  <div class="question" id="question"></div>
  <div class="controls">
    <button id="rec">● Ghi âm</button>
    <div class="meter" aria-hidden="true"><i id="level"></i></div>
    <button id="play" disabled>▶ Nghe lại</button>
    <button id="prev">←</button><button id="next">→</button>
  </div>
  <div id="status" role="status"></div>
  <div class="meta"><kbd>Space</kbd> ghi / dừng · <kbd>←</kbd> <kbd>→</kbd> chuyển câu · <kbd>P</kbd> nghe lại</div>
  <dl class="ref" id="ref" hidden>
    <dt>Đáp án</dt><dd id="answer"></dd>
    <dt>Ý chính</dt><dd id="facts"></dd>
    <dt>Ghi chú</dt><dd id="note"></dd>
  </dl>
  <audio id="audio" preload="none"></audio>
</main>
<script>
const RATE = 16000;
let items = [], idx = 0, stream, recorder, chunks = [], analyser, raf;
const $ = id => document.getElementById(id);

async function load() {
  items = await (await fetch("/api/items")).json();
  const first = items.findIndex(i => !i.recorded);
  render(first < 0 ? 0 : first);
}

function render(i) {
  idx = Math.max(0, Math.min(items.length - 1, i));
  const it = items[idx];
  $("list").replaceChildren(...items.map((x, k) => {
    const b = document.createElement("button");
    b.setAttribute("aria-current", k === idx);
    b.innerHTML = `<span class="n">${k + 1}</span><span class="q"></span><span class="s">${x.recorded ? "✓" : ""}</span>`;
    b.querySelector(".q").textContent = x.question;
    b.onclick = () => render(k);
    return b;
  }));
  $("list").children[idx].scrollIntoView({ block: "nearest" });
  $("count").textContent = `${items.filter(x => x.recorded).length} / ${items.length} đã ghi`;
  $("meta").textContent = `${idx + 1} / ${items.length} · ${it.file} → ${it.wav}`;
  $("question").textContent = it.question;
  $("ref").hidden = !("answer" in it);
  $("answer").textContent = (it.answer || "") + (it.answerable === false ? "  (không trả lời được từ ảnh)" : "");
  $("facts").replaceChildren(...(it.key_facts || []).map(f => {
    const s = document.createElement("span"); s.className = "fact"; s.textContent = f; return s; }));
  $("note").textContent = it.note || "";
  $("play").disabled = !it.recorded;
  $("audio").src = it.recorded ? `/audio/${encodeURIComponent(it.wav)}?t=${Date.now()}` : "";
  setStatus(it.recorded ? "Đã có bản ghi — ghi lại để thay thế." : "Chưa ghi.");
}

function setStatus(text, err = false) { $("status").textContent = text; $("status").className = err ? "err" : ""; }

async function start() {
  stream ??= await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1 } });
  const ctx = new AudioContext();
  analyser = ctx.createAnalyser(); analyser.fftSize = 512;
  ctx.createMediaStreamSource(stream).connect(analyser);
  const buf = new Float32Array(analyser.fftSize);
  const tick = () => { analyser.getFloatTimeDomainData(buf);
    let peak = 0; for (const v of buf) peak = Math.max(peak, Math.abs(v));
    $("level").style.width = Math.min(100, peak * 140) + "%"; raf = requestAnimationFrame(tick); };
  tick();
  chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = e => chunks.push(e.data);
  recorder.onstop = () => { cancelAnimationFrame(raf); $("level").style.width = "0"; ctx.close(); save(); };
  recorder.start();
  $("rec").classList.add("on"); $("rec").textContent = "■ Dừng";
  setStatus("Đang ghi… nói câu hỏi rồi bấm Space.");
}

function stop() { recorder.stop(); $("rec").classList.remove("on"); $("rec").textContent = "● Ghi âm"; }

async function save() {
  const it = items[idx];
  try {
    const encoded = await new Blob(chunks).arrayBuffer();
    const decoded = await new AudioContext().decodeAudioData(encoded);
    const off = new OfflineAudioContext(1, Math.ceil(decoded.duration * RATE), RATE);
    const src = off.createBufferSource(); src.buffer = decoded; src.connect(off.destination); src.start();
    const pcm = (await off.startRendering()).getChannelData(0);
    if (decoded.duration < 0.5) return setStatus("Bản ghi quá ngắn — thử lại.", true);
    const r = await fetch("/api/audio/" + encodeURIComponent(it.wav), { method: "POST", body: wav(pcm) });
    if (!r.ok) throw new Error(await r.text());
    it.recorded = true;
    render(idx);
    setStatus(`Đã lưu ${it.wav} (${decoded.duration.toFixed(1)} s). Bấm → để sang câu tiếp.`);
  } catch (e) { setStatus("Lỗi khi lưu: " + e.message, true); }
}

function wav(samples) {               // 16-bit PCM mono WAV
  const buf = new ArrayBuffer(44 + samples.length * 2), v = new DataView(buf);
  const str = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); str(8, "WAVE");
  str(12, "fmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, RATE, true); v.setUint32(28, RATE * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  str(36, "data"); v.setUint32(40, samples.length * 2, true);
  samples.forEach((s, i) => v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s)) * 0x7fff, true));
  return new Blob([buf], { type: "audio/wav" });
}

const toggle = () => recorder?.state === "recording" ? stop()
  : start().catch(e => setStatus("Không mở được micro: " + e.message, true));
$("rec").onclick = toggle;
$("play").onclick = () => $("audio").play();
$("prev").onclick = () => render(idx - 1);
$("next").onclick = () => render(idx + 1);
addEventListener("keydown", e => {
  if (e.target.closest("button") && e.key === " ") e.preventDefault();
  if (e.key === " ") { e.preventDefault(); toggle(); }
  else if (recorder?.state === "recording") return;
  else if (e.key === "ArrowRight") render(idx + 1);
  else if (e.key === "ArrowLeft") render(idx - 1);
  else if (e.key.toLowerCase() === "p" && items[idx].recorded) $("audio").play();
});
load();
</script>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--qa", type=Path, required=True, help="JSONL with file + question per line")
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="where the WAVs are written")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--https", action="store_true",
                        help="serve HTTPS on all interfaces with a self-signed certificate, so a "
                             "phone on the same Wi-Fi can record (browsers only allow the mic on "
                             "https or localhost)")
    parser.add_argument("--review", action="store_true",
                        help="also show answer / key facts / note under each question (Q&A review); "
                             "off by default so the recording page shows only the question")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    items = []
    for line in args.qa.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            # Reference fields are shown under the question when present, so the same page
            # doubles as the review page for the Q&A set.
            ref = ("answer", "key_facts", "answerable", "note") if args.review else ()
            items.append({**{k: row[k] for k in ref if k in row},
                          "file": row["file"], "question": row["question"],
                          "wav": Path(row["file"]).stem + ".wav"})
    wavs = {it["wav"] for it in items}
    files = {it["file"] for it in items}

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body: bytes, ctype="text/plain; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _file(self, path: Path):
            if not path.is_file():
                return self._send(HTTPStatus.NOT_FOUND, b"not found")
            self._send(HTTPStatus.OK, path.read_bytes(),
                       mimetypes.guess_type(path.name)[0] or "application/octet-stream")

        def do_GET(self):
            path = self.path.split("?")[0]
            name = path.rsplit("/", 1)[-1]
            if path == "/":
                self._send(HTTPStatus.OK, PAGE.encode(), "text/html; charset=utf-8")
            elif path == "/api/items":
                body = [{**it, "recorded": (args.out / it["wav"]).is_file()} for it in items]
                self._send(HTTPStatus.OK, json.dumps(body, ensure_ascii=False).encode(),
                           "application/json; charset=utf-8")
            elif path.startswith("/images/") and name in files:
                self._file(args.images / name)
            elif path.startswith("/audio/") and name in wavs:
                self._file(args.out / name)
            else:
                self._send(HTTPStatus.NOT_FOUND, b"not found")

        def do_POST(self):
            name = self.path.split("?")[0].rsplit("/", 1)[-1]
            if not self.path.startswith("/api/audio/") or name not in wavs or not NAME.match(name):
                return self._send(HTTPStatus.NOT_FOUND, b"unknown item")
            length = int(self.headers.get("Content-Length", 0))
            if not 44 < length <= MAX_UPLOAD:
                return self._send(HTTPStatus.BAD_REQUEST, b"bad size")
            data = self.rfile.read(length)
            if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
                return self._send(HTTPStatus.BAD_REQUEST, b"not a WAV file")
            (args.out / name).write_bytes(data)
            self.log_message("saved %s (%d bytes)", name, length)
            self._send(HTTPStatus.OK, b"ok")

    print(f"{len(items)} questions, recordings -> {args.out}")
    if not args.https:
        server = ThreadingHTTPServer((args.host, args.port), Handler)
        print(f"Open http://localhost:{args.port}/  (Ctrl-C to stop)")
    else:
        host = "0.0.0.0" if args.host == "127.0.0.1" else args.host
        server = ThreadingHTTPServer((host, args.port), Handler)
        cert, key = self_signed_cert(args.out.parent / ".cert")
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(cert, key)
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
        print("Open on the phone (same Wi-Fi), accept the certificate warning, allow the mic:")
        for ip in lan_ips():
            print(f"    https://{ip}:{args.port}/")
        print("(Ctrl-C to stop)")
    server.serve_forever()


def lan_ips() -> list[str]:
    ips = set()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))              # no packet is sent; picks the outbound address
            ips.add(s.getsockname()[0])
    except OSError:
        pass
    try:
        ips.update(ip for ip in socket.gethostbyname_ex(socket.gethostname())[2]
                   if not ip.startswith("127."))
    except OSError:
        pass
    return sorted(ips)


def self_signed_cert(directory: Path) -> tuple[Path, Path]:
    """A throwaway self-signed certificate for LAN recording (made once, valid 30 days)."""
    cert, key = directory / "cert.pem", directory / "key.pem"
    if cert.is_file() and key.is_file():
        return cert, key
    import datetime
    import ipaddress
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    directory.mkdir(parents=True, exist_ok=True)
    pkey = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "xeye-recorder")])
    now = datetime.datetime.now(datetime.timezone.utc)
    san = [x509.DNSName("localhost")] + [x509.IPAddress(ipaddress.ip_address(ip)) for ip in lan_ips()]
    crt = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
           .public_key(pkey.public_key()).serial_number(x509.random_serial_number())
           .not_valid_before(now - datetime.timedelta(minutes=5))
           .not_valid_after(now + datetime.timedelta(days=30))
           .add_extension(x509.SubjectAlternativeName(san), critical=False)
           .sign(pkey, hashes.SHA256()))
    key.write_bytes(pkey.private_bytes(serialization.Encoding.PEM,
                                       serialization.PrivateFormat.TraditionalOpenSSL,
                                       serialization.NoEncryption()))
    cert.write_bytes(crt.public_bytes(serialization.Encoding.PEM))
    return cert, key


if __name__ == "__main__":
    main()
