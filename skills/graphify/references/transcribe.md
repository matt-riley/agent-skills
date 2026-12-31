# graphify reference: transcribe video and audio

Load this only when `detect` reported `video` files. `pipeline` is defined in [`default-build-workflow.md`](default-build-workflow.md).

1. Write a one-sentence domain hint for Whisper yourself, from the top god node labels (in the detect output, or the analysis file of an earlier run). Example for `kubernetes, deployment, pod, helm`: `"DevOps discussion about Kubernetes deployments and Helm charts. Use proper punctuation and paragraph breaks."` If the corpus is *only* video, omit `--prompt`; the default is generic.
2. Transcribe. The model defaults to `base`; pass on the user's `--whisper-model`:

   ```bash
   pipeline transcribe --prompt "HINT" [--model medium]
   ```

3. Read the transcript paths from `graphify-out/.graphify_transcripts.json` and add them to the docs list before Step 3 Part B.
4. Tell the user `Transcribed N video file(s) -> treating as docs`. If a file fails, print a warning and continue with the rest.
