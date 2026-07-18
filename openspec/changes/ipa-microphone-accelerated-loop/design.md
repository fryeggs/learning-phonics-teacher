# Design

## Invariants

1. IPA is factual course data and is never hidden by a beginner cue preference.
2. A foundation repetition is counted only after a microphone capture attempt.
3. Raw microphone audio remains in browser memory and is never uploaded.
4. Browser speech recognition is intelligibility feedback, not phoneme scoring or mastery.
5. Hints, scaffolded retries, story comprehension, and pronunciation remain excluded
   from independent phonics certification.
6. Cumulative transfer cannot sample a rule later than the current teaching target.

## Microphone flow

On a direct user click, request `getUserMedia({audio: true})`. Show explicit
preparing, listening, speech-heard, and finished states. Record the same short
attempt with `MediaRecorder` when available and expose a local playback control.
When Web Speech Recognition exists, assess whether the target word or short
phrase was understood. Otherwise keep the recording/self-comparison path and
label automatic assessment unavailable. Stop every media track after the attempt
and revoke object URLs on replacement/unmount.

In an insecure context, do not pretend microphone support exists. Link to the
deployment's already-configured Tailscale HTTPS origin through a Vite build
variable. This changes no listener, firewall, certificate, or Tailscale state.

## Fast learning loop

The child sees one compact memory card: printed code, IPA, Chinese mouth cue, and
audio. The same target is immediately used in an anchor word, microphone attempt,
reading choice, sound-to-print spelling, and a cumulative sentence/story. Teacher
sessions retain recall but use different current-rule words before repeats and
never label future rules as transfer.

## Compatibility and rollback

No schema or stored-session migration is required. New frontend fields are
optional. Restore the pre-iteration source snapshot and previous two images to
roll back; the database is reusable unchanged.
