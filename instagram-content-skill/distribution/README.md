# Instagram Studio for Codex

[Download the Instagram Studio v1.0.1 plugin package](instagram-studio-codex.zip). It includes Instagram Content, Confusion Loop, Footage Rescue, Metric Tradeoff, and Reel Renderer. This version includes the Reel Renderer fixes from commit `2c1afa7`. Instagram Content reads its workflow from your project checkout.

1. Extract the ZIP. Open a terminal in the extracted `instagram-studio` folder.
2. Run `codex plugin marketplace add .` and then `codex plugin add instagram-studio@instagram-studio-local`. You can also install Instagram Studio from the Instagram Studio Local source in the desktop Plugins Directory after adding the marketplace.
3. Verify installation with `codex plugin list --marketplace instagram-studio-local`. Start a new chat in the Instagram content project and select Instagram Studio.

The drafting checks require Python 3. Rendering a Reel also requires FFmpeg and FFprobe. The archive contains an installation README and the versioned plugin package. Keep the extracted marketplace folder for future installs and refreshes.
