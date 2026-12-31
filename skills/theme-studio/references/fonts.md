# Font pairings that work

All on Google Fonts unless marked system. `display` / `sans` / `mono`.

| Mood | Display | Sans | Mono | Notes |
|---|---|---|---|---|
| neutral, precise | Inter | Inter | JetBrains Mono | the safe default; tighten tracking on headings |
| Apple-native | system-ui | system-ui | ui-monospace | SF on Apple devices, no download; best for SwiftUI apps |
| engineered, dense | IBM Plex Sans | IBM Plex Sans | IBM Plex Mono | one family, three cuts |
| friendly, rounded | Figtree | Figtree | JetBrains Mono | warm without being childish |
| modern, geometric | Manrope | Manrope | JetBrains Mono | clean apps, fintech |
| bold, launch | Space Grotesk | Inter | JetBrains Mono | grotesk headings only, never body |
| editorial, literate | Newsreader | Inter | JetBrains Mono | serif display, `displayStyle: serif` |
| classic, bookish | Source Serif 4 | Source Sans 3 | Source Code Pro | one superfamily |
| elegant, premium | Fraunces | Inter | JetBrains Mono | use Fraunces at 500, not heavier |
| technical, terminal | JetBrains Mono | Inter | JetBrains Mono | mono headings for dev tools |
| soft, health | DM Sans | DM Sans | DM Mono | gentle, good at small sizes |
| humanist, calm | Instrument Sans | Instrument Sans | JetBrains Mono | quiet and readable |

## Rules

- Body faces must have open shapes and a tall x-height: Inter, Figtree, DM Sans, Plex, Source Sans.
- A serif display needs `displayStyle: serif` so fallbacks stay serif.
- Never two different sans faces side by side; pair sans with serif or mono.
- For SwiftUI, a Google font must be bundled in the app and listed in Info.plist
  (`UIAppFonts`). `system-ui` needs nothing.
