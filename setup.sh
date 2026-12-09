#!/usr/bin/env bash
# One-time setup per session: Python packages + Kokoro voice model with word-timing output.
set -e
pip install -q --break-system-packages kokoro-onnx soundfile onnx numpy pillow scipy 2>&1 | grep -v WARNING || true
M=~/models; mkdir -p $M
[ -f $M/voices-v1.0.bin ] || curl -sL -o $M/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
[ -f $M/kokoro-v1.0.onnx ] || curl -sL -o $M/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
if [ ! -f $M/kokoro-dur-fp32.onnx ]; then
python3 - <<'PY'
import onnx, os
M = os.path.expanduser("~/models")
m = onnx.load(M + "/kokoro-v1.0.onnx")
m.graph.node.append(onnx.helper.make_node("Identity", ["/encoder/Clip_output_0"], ["duration"]))
m.graph.output.append(onnx.helper.make_tensor_value_info("duration", onnx.TensorProto.FLOAT, None))
onnx.save(m, M + "/kokoro-dur-fp32.onnx")
print("full-quality voice model ready (with word timings)")
PY
fi
which ffmpeg >/dev/null && echo "ffmpeg ok"
