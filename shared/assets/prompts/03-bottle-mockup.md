# Prompt: bottle mockup (the real label pasted in)

Step 1: render the bottle without a label:

```
Photorealistic {white HDPE | amber PET | frosted glass} supplement bottle, {volume} cc, with a
{white | black} screw cap, three-quarter view, on a {surface}, soft studio light, shallow depth
of field. The bottle has a blank, plain {white} wrap-around label area {height} mm tall. No text,
no logos anywhere. {aspect}, high resolution.
```

Step 2: composite the **real** `preview.png` (or the PDF rendered at 600 dpi) onto the label area
in an image editor, or ask the image model to "place this exact label image onto the bottle's
label area without changing any text". Then check every word against the PDF. Models redraw
text; if anything changed, composite by hand instead.
