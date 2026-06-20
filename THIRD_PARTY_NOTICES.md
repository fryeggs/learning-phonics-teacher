# Third-Party Notices

## Sound City Reading recordings

The phonics metadata and download script reference recordings by Kathryn J. Davis / Sound City Reading.
The source website permits teachers, parents, tutors, and school systems to download audio for use with their students, but states that the materials remain copyrighted and all rights are reserved.

For that reason, the MP3 recordings are not distributed in this repository. Run the following command only when your use complies with the source site's terms:

```bash
python scripts/sync_human_phonics_audio.py
```

The script records the original page, download URL, file hash, and credit in `frontend/public/audio/phonics/human/manifest.json`.

- Copyright and source: https://www.soundcityreading.net/individual-alphabet-sounds---abc-order.html
- Credit: Sound City Reading / Kathryn J. Davis

## Reference PDFs

Reference PDFs used during curriculum analysis are not distributed in this repository. The checked-in curriculum is a structured implementation written for this project, not a copy of those documents.
