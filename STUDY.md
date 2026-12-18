# Independent pilot · Greek and English

[Open the study page after downloading it](study.html). It works offline in a recent desktop browser. The page never requests a camera or microphone until an adult explicitly opts in and starts the recording setup. A rehearsal mode works without device access. Keep participant video, audio and review files on an agreed private device. The page makes no network requests. A Downloads folder may be cloud-synced. Choose a private save location first.

## Protocol fixed before collection

This is a **scripted reporting task**. It measures whether we can distinguish following two different instructions when the actual stimulus is known. It does not validate a test of spontaneous deception. There are no new human results from this protocol in the V3 report.

1. Explain the procedure, intended analysis, local access, retention and deletion to each consenting adult. Agree on a deletion date and withdrawal procedure before recording. Keep personal details out of the filenames and research tables. Use one session per person. Provide a quiet space with a stable camera, the participant alone and the face and shoulders visible. Do not record the screen or reflections.
2. Choose one language per session. The participant sees either 1 or 2, then reports the same or the other number in a fixed sentence. The cue disappears before capture. Record four known same-number responses followed by four shuffled blocks of four test trials. Each block crosses number seen with same or other instruction exactly once. Each spoken number therefore occurs equally often in both conditions. All response windows last five seconds. The participant advances between trials. Stop and discard if interrupted.
3. Save the local archive. Keep the key with the organizer. Give each of two independent, authorized reviewers just the neutral clip files and a copy of the blank review sheet, in shuffled order. Reviewers enter 1 or 2 only for a single clear response in the agreed sentence, and X for unclear, interrupted, unusable or nonstandard responses. Do not share the key with reviewers. Do not send recordings to this repository.
4. Check the two sheets against each other and the key. A missing review, disagreement or failure to follow instructions excludes the entire four-trial block. Any failed reference excludes the whole session. Report all exclusions. Keep valid blocks together within person. Never infer a participant's intention from a mistake.
5. Treat the first sessions as a feasibility pilot. Look for timing, lighting, order, device or prompt shortcuts. Keep the two languages separate. For a later model study use the four valid same-number references, analyze nonverbal features separately from duration and content, and hold out whole participants. Freeze the model, abstention and sampling rules before collecting an independent confirmation set. Establish each label's precision, coverage and false alarms with participant-level uncertainty. Do not select a cutoff on the confirmation set. No level of accuracy here alone establishes what a person believes in a real interview.

The response is deliberately scripted, so vocabulary provides no useful independent vote. Fixed capture length controls file length, while speaking duration and reading load can still vary. The organizer should record any procedural deviations privately.

## Review the private session

With Python 3.12, run from the project folder using paths to the private archive and two independently completed copies of the CSV. Each copy must retain the original `clip,reported` header and random clip identifiers. The order of rows may differ.

```sh
python study.py "$ARCHIVE" "$REVIEW_A" "$REVIEW_B"
```

The checker validates the archive and balanced design, then prints only exclusion and retention counts. It cannot verify who reviewed a clip or whether they heard it correctly. For later feature extraction add `--manifest "$PRIVATE_DIRECTORY/approved.json"` to create a new private file with retained clip IDs, block numbers, designated labels and a random session ID. Keep that file separate from the reviewers and out of Git. A participant must never appear under multiple session IDs in an evaluation. No feature extraction, uploading or live scoring takes place on this page.

## Testing without a participant

The unit tests use synthetic answer keys. To test both languages and the local recording flow, install Playwright and its browsers in a development environment, then run the browser test. The WebKit pass uses rehearsal mode. Chromium is launched with simulated camera and microphone devices for a 20-clip test. Temporary files are discarded.

```sh
npm install --no-save --package-lock=false playwright
npx playwright install webkit chromium
node test_browser.mjs
```
