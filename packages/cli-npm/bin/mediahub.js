#!/usr/bin/env node
/**
 * MediaHub Downloader CLI
 *
 * Talks to a MediaHub backend over HTTP. Point it at a local server
 * (mediahub serve) or a hosted instance with --api / MEDIAHUB_API.
 *
 *   mediahub <url> [--mp3|--mp4] [-q 1080|320] [-o DIR] [--api URL]
 *   mediahub analyze <url> [--api URL]
 *   mediahub server ...        # print info about starting a local server
 *   mediahub help | version
 */
"use strict";

const fs = require("fs");
const path = require("path");
const { createWriteStream } = require("fs");
const { pipeline } = require("stream/promises");

const VERSION = "3.0.0";
const DEFAULT_API = process.env.MEDIAHUB_API || "http://localhost:8000";

const HELP = `
MediaHub Downloader v${VERSION}

USAGE
  mediahub <url> [options]              Download MP4 or MP3
  mediahub analyze <url> [options]      Show media info and formats
  mediahub server                       Info on running a local backend
  mediahub help | version

OPTIONS
  --mp3, --audio-only    Extract MP3 audio
  --mp4                  Force MP4 video (default)
  -q, --quality QUAL     MP4: best|2160|1440|1080|720|480|360   MP3: 320|192|128
  -o, --output DIR       Save folder (default: current directory)
  -f, --format-id ID     Exact yt-dlp format id
  --list-formats         Print available formats and exit
  --api URL              MediaHub backend URL (default: ${DEFAULT_API})
  --json                 Print raw JSON

EXAMPLES
  mediahub "https://youtu.be/dQw4w9WgXcQ" --mp3 -q 320 -o ~/Music
  mediahub "https://youtube.com/watch?v=..." --mp4 -q 1080
  mediahub analyze "https://vimeo.com/1234" --api https://your-app.onrender.com
`;

function parse(args) {
  const opts = {
    _: [],
    mp3: false,
    mp4: false,
    listFormats: false,
    json: false,
    api: DEFAULT_API,
  };
  const values = {
    "-q": "quality",
    "--quality": "quality",
    "-o": "output",
    "--output": "output",
    "-f": "formatId",
    "--format-id": "formatId",
    "--api": "api",
  };
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (values[a]) {
      const v = args[++i];
      if (v === undefined) throw new Error(`Missing value for ${a}`);
      opts[values[a]] = v;
    } else if (a === "--mp3" || a === "--audio-only") opts.mp3 = true;
    else if (a === "--mp4") opts.mp4 = true;
    else if (a === "--list-formats") opts.listFormats = true;
    else if (a === "--json") opts.json = true;
    else if (a.startsWith("-")) throw new Error(`Unknown option: ${a}`);
    else opts._.push(a);
  }
  return opts;
}

function bail(message, code = 1) {
  process.stderr.write(`Error: ${message}\n`);
  process.exit(code);
}

async function request(opts, method, urlPath, body) {
  const url = `${opts.api.replace(/\/$/, "")}${urlPath}`;
  const init = { method, headers: { Accept: "application/json" } };
  if (body !== undefined) {
    init.body = JSON.stringify(body);
    init.headers["Content-Type"] = "application/json";
  }
  const res = await fetch(url, init);
  let data = {};
  try { data = await res.json(); } catch {}
  if (!res.ok) {
    throw new Error(`${res.status} ${data.error || "request failed"}`);
  }
  return data;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const pad = (s, n) => String(s).padEnd(n);

async function waitForJob(opts, jobId, json) {
  let last = null;
  for (;;) {
    const job = await request(opts, "GET", `/api/jobs/${jobId}`);
    last = job;
    if (job.status === "completed" || job.status === "failed" || job.status === "cancelled") {
      return job;
    }
    if (!json) {
      const status = pad(job.status || "", 11);
      const pct = String(job.progress || 0).padStart(3);
      const speed = job.speed || "";
      const eta = job.eta || "";
      process.stdout.write(`\r  ${status} ${pct}%  ${speed.padEnd(12)} ETA ${eta.padEnd(8)}`);
    }
    await sleep(1000);
  }
}

async function downloadFile(opts, job, output) {
  const base = opts.api.replace(/\/$/, "");
  let target;
  if (output) {
    const st = fs.statSync(output, { throwIfNoEntry: false });
    if (st && st.isDirectory()) {
      const name = job.file_path ? path.basename(job.file_path) : `${job.id}.bin`;
      target = path.join(output, name);
    } else if (st && st.isFile()) {
      target = output;
    } else {
      fs.mkdirSync(path.dirname(output), { recursive: true });
      target = output;
    }
  } else {
    const name = job.file_path ? path.basename(job.file_path) : `${job.id}.bin`;
    target = path.join(process.cwd(), name);
  }
  const res = await fetch(`${base}/api/jobs/${job.id}/file`);
  if (!res.ok) throw new Error(`file download failed: ${res.status}`);
  await pipeline(res.body, createWriteStream(target));
  return target;
}

async function analyze(opts) {
  const url = opts._[0];
  if (!url) bail("No URL provided.");
  const info = await request(opts, "POST", "/api/analyze", { url });
  if (opts.json) { console.log(JSON.stringify(info, null, 2)); return; }
  console.log(`Title:    ${info.title}`);
  console.log(`Uploader: ${info.uploader || "Unknown"}`);
  console.log(`Duration: ${info.duration_str || "N/A"}`);
  console.log(`Views:    ${info.views != null ? Number(info.views).toLocaleString() : "N/A"}`);
  console.log("\nFormats:");
  for (const f of (info.formats || []).slice(0, 40)) {
    console.log(`  ${pad(f.format_id || "", 10)}  ${pad(f.ext || "", 5)} ${pad(f.resolution || "audio", 12)} ${f.note || ""}`);
  }
}

async function download(opts) {
  const url = opts._[0];
  if (!url) bail("No URL provided.");
  const mediaType = opts.mp3 ? "mp3" : "mp4";
  const quality = opts.quality || (mediaType === "mp3" ? "192" : "best");

  if (opts.listFormats) return analyze(opts);

  const payload = {
    url,
    media_type: mediaType,
    quality,
    title: "",
  };
  if (opts.output) payload.output_path = opts.output;
  if (opts.formatId) payload.format_id = opts.formatId;

  const created = await request(opts, "POST", "/api/jobs", payload);
  const jobId = created.id;
  if (opts.json || process.stdout.isTTY === false) {
    console.log(`Queued ${jobId} (${mediaType.toUpperCase()}, ${quality}) at ${opts.api}`);
  }
  const job = await waitForJob(opts, jobId, opts.json);
  process.stdout.write("\n");
  if (job.status !== "completed") {
    bail(`${job.status}: ${job.error || ""}`);
  }
  const dest = await downloadFile(opts, job, opts.output);
  if (opts.json) {
    console.log(JSON.stringify({ id: jobId, status: "completed", file: dest }, null, 2));
  } else {
    console.log(`Saved: ${dest}`);
  }
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length === 0 || args.includes("--help") || args.includes("-h") || args[0] === "help") {
    console.log(HELP);
    return;
  }
  if (args[0] === "--version" || args[0] === "version") {
    console.log(VERSION);
    return;
  }
  if (args[0] === "server") {
    console.log("Run the MediaHub backend locally with:\n  mediahub serve   (Python, bundled desktop)");
    console.log("Or point --api at a hosted instance, e.g.:\n  mediahub <url> --api https://your-app.onrender.com");
    return;
  }
  if (args[0] === "analyze") {
    const opts = parse(args.slice(1));
    await analyze(opts);
    return;
  }
  const opts = parse(args);
  await download(opts);
}

main().catch((err) => bail(err.message));