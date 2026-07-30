# Drop her photos here

Any name, any order. `python3 build.py` picks them up automatically.

**To aim a photo at a specific gallery slot**, name the file after the style —
the match is loose, so all of these work for "Knotless braids, medium":

    knotless-braids-medium.jpg
    knotless braids medium.JPG
    knotless_medium.png

**Anything unmatched** fills the remaining slots in alphabetical order, so you
can also just dump 8 photos in and let it sort itself out.

Formats: jpg, jpeg, png, webp.

Size them before dropping them in. Photos are embedded directly into
`index.html` so the page works as a single shareable file with no hosting, but
that means a 4 MB photo becomes ~5.3 MB of HTML. Aim for roughly 1200px on the
long edge and under 300 KB each:

    sips -Z 1200 *.jpg          # macOS, resizes in place
