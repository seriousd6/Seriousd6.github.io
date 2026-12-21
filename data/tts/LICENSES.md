# Natural reading voice: sources and licences

The "Natural" voices in the reader's Listen bar and on Today run in the browser from these files.
Nothing is fetched from another server.

| Files | What it is | Licence | Source |
|---|---|---|---|
| `model/` (config, tokenizer, `onnx/model_quantized.onnx.part1` + `.part2`, `voices/*.bin`) | Kokoro-82M v1.0, ONNX export, 8-bit quantized. The two parts are the published file `onnx/model_quantized.onnx` cut in half; `onnx/parts.json` gives its SHA-256. Voices: af_heart, am_michael, bf_emma, bm_george | Apache-2.0 | https://huggingface.co/hexgrad/Kokoro-82M, https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX (commit 1939ad2a8e416c0acfeecc08a694d14ef25f2231) |
| `runtime/kokoro.web.js` | kokoro-js 1.2.1, browser build. It bundles Transformers.js 3.5.1 (Apache-2.0) and phonemizer.js (Apache-2.0) | Apache-2.0 | https://www.npmjs.com/package/kokoro-js, https://github.com/huggingface/transformers.js, https://github.com/xenova/phonemizer.js |
| (inside `runtime/kokoro.web.js`) | eSpeak NG, compiled to WebAssembly by phonemizer.js, turns words into sounds | GPL-3.0-or-later | Source code: https://github.com/espeak-ng/espeak-ng |
| `runtime/ort-wasm-simd-threaded.jsep.mjs`, `.wasm` | ONNX Runtime Web 1.22.0-dev.20250409-89f8206ba4, as shipped in @huggingface/transformers 3.5.1 | MIT | https://github.com/microsoft/onnxruntime |

The files are unchanged copies, apart from the model being cut into two parts.
eSpeak NG is free software: you can redistribute and change it under the GNU General Public License,
version 3 or later (https://www.gnu.org/licenses/gpl-3.0.html). Its full source is at the address above.
