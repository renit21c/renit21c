[Back to the catalog](README.md#top-picks)

# NightSight AI

How much detail can you recover from a dark CCTV frame? Brightening a frame also makes its noise easier to see. I built a side-by-side viewer so I could compare the output against the original at each step.

![NightSight AI interface comparing the input frame and the enhanced image](https://whoisren.vercel.app/assets/projects/ai/night.png)

## How it works

1. **Brighten the frame.** A U-Net lifts shadows in the low-light input.
2. **Reduce noise.** DnCNN processes the brighter frame to suppress noise.
3. **Compare the result.** The original stays visible so the viewer can check which details changed.

I built the pipeline with Python and PyTorch.

[Explore more projects](https://whoisren.vercel.app/#projects)
