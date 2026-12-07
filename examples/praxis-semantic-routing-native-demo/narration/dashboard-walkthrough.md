# Dashboard click-by-click walkthrough

Open the native dashboard after slide 11. It is a recorded Kubernetes replay using receipt-verified classifier evidence and simulated generation. Its controls perform local animation only.

1. Select **Factual question · full history**. Click **Replay request**. Confirm MEDIUM leads and the small VCR receipt shows Qwen/Qwen3-0.6B with a 32-token cap.
2. Select **Math proof · full history**. Keep the exact final user message visible and click **Replay request**. Confirm REASONING leads and the large VCR receipt shows Qwen/Qwen3-1.7B with a 32-token cap.
3. Select **Math proof · final message only** and click **Replay request**. Confirm the earlier proof messages are explicitly absent from this fixture, MEDIUM leads, and the small VCR receipt shows Qwen/Qwen3-0.6B with a 32-token cap.
4. Select **Streaming response** and click **Replay request**. Point to the client first event at 92.72 ms and terminal event at 232.86 ms, then the backend data and DONE timings at 61.45 ms and 201.64 ms.
5. Click **Reset requests**. Confirm the ledger returns to zero. No replay click sends inference traffic.

The spoken dashboard script and dashboard-click-cues.json in the media output give the measured cue times. Keep enough time after each click for the route highlight, rank panel, and receipt panel to finish animating.
