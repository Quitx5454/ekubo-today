# Ekubo Today

A fan-run daily front page about [Ekubo](https://ekubo.org), written live from Ekubo's public API.
Live at https://ekubo-today.vercel.app

Not affiliated with Ekubo. The maker also launched $TODAY, a fan-made memecoin paired with EKUBO.

| Where | What |
| --- | --- |
| `src/` | The page you edit, its fonts and the bear |
| `site/` | What Vercel serves. `site/index.html` is made by `npm run build`; `site/api/visits.js` counts readers |
| `test/`, `tools/check_page.py` | Tests |
| `tools/video/` | The promo video, drawn frame by frame from the real page |

```
npm run build       # src/index.html -> site/index.html
npm test            # needs only Node
npm run test:page   # needs Chrome and: pip install playwright
npm run video       # also needs ffmpeg, numpy, scipy
```

Fonts: Besley and Source Serif 4, both under the SIL Open Font License.
