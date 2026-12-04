# Architecture notes

The input is decoded into sampled RGB frames. Frame differences estimate motion and provide a rough horizontal center. Window means rank candidate intervals; non-overlap prevents showing the same interval repeatedly. Exponential smoothing reduces crop jitter, and clamping keeps the crop inside the source canvas. The chosen segment is encoded as a vertical preview and independently probed and fully decoded. A SHA-256 identifies the produced artifact.

This is a deliberately measurable baseline. Camera motion, cuts, multiple subjects and stationary speakers can defeat motion centroids. It does not understand speech, narrative, identities or highlights. The original fixture gives a repeatable controlled example, not a real-world benchmark.

A model-backed system could substitute a detector/tracker and audio/transcript/visual scoring adapters, retain timestamps and confidence, and use a resource-aware scheduler to admit GPU work within memory limits. Those are design boundaries, not features implemented here. A production renderer would retain source-resolution media, audio and color metadata, and verify output duration, frame rate and provenance.

No private model weights, production algorithms, internal benchmarks, user media, deployment configuration or publishing tokens are included.
