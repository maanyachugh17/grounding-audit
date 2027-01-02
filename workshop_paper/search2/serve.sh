# starts the local LLM judge with the settings of judge2/run.sh, runs the command given, then stops the server
"$S/llamacpp/llama-b13893/llama-server" -m "$S/models/gemma12/gemma-4-12b-it-qat-q4_0.gguf" --host 127.0.0.1 --port 8791 -np 4 -c 16384 -ngl 99 --offline --no-ui --reasoning off > "$S/gemma_server3.log" 2>&1 & SP=$!
trap "kill $SP 2>/dev/null" EXIT
for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:8791/health | grep -q '"ok"' && break; kill -0 $SP 2>/dev/null || { echo "server stopped"; exit 1; }; sleep 1; done
"$@"
