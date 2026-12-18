# face-api (vendored for Nebula 9's cover words)

The Winter Ball cover places the guest's words around every face in their photo, so the words never cover a face
(Kathi, Dec 12). Faces are found in the guest's own browser; nothing is sent anywhere.

- `face-api.js`: Face-API 1.7.15 by Vladimir Mandic (MIT licence, see LICENSE), github.com/vladmandic/face-api,
  copied unchanged from the npm package `@vladmandic/face-api` (dist/face-api.js; TensorFlow.js is bundled inside).
- `tiny_face_detector_model.bin` and `tiny_face_detector_model-weights_manifest.json`: its Tiny Face Detector model
  (about 190 KB), copied unchanged from the same package's model/ folder.

index.html loads these when the covers are made: from Dec 20, a moment after someone walks into the Photobooth
(search FACES and GETTING READY EARLY in index.html).
