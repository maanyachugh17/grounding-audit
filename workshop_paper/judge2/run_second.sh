# after run.sh (pid 33905) ends, scores the second model's answers with the same server settings
while kill -0 33905 2>/dev/null || kill -0 34783 2>/dev/null; do sleep 2; done
[ -f results.json ] || { echo "main run left no results, so this one did not start"; exit 1; }
"$S/llamacpp/llama-b13893/llama-server" -m "$S/models/gemma12/gemma-4-12b-it-qat-q4_0.gguf" --host 127.0.0.1 --port 8791 -np 4 -c 16384 -ngl 99 --offline --no-ui --reasoning off > "$S/gemma_server2.log" 2>&1 & SP=$!
trap "kill $SP 2>/dev/null" EXIT
for i in $(seq 1 120); do curl -s -m 2 http://127.0.0.1:8791/health | grep -q '"ok"' && break; kill -0 $SP 2>/dev/null || { echo "server stopped"; exit 1; }; sleep 1; done
python3 score_second.py
