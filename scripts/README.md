# Profile images

The images in `assets/` are generated, not drawn by hand. They follow the design system of
[razvan-mocanu-site](https://github.com/QuintyHH/razvan-mocanu-site): the ember band, the
"raz." wordmark, the card anatomy and the ember scale.

```powershell
python scripts/build.py
```

That writes a light and a dark version of each image. Then open `scripts/preview.html` in a
browser to see them laid out as GitHub shows them, side by side.

- **Words and data** live at the top of `build.py`: the stack columns, the Iris and Lex cards,
  and the graph pattern.
- **Colours** are the site's tokens, in `THEMES`.
- **Avatars** (`avatars/`) are Iris's and Lex's own, embedded in their cards for the same reason
  as the font.
- **Geist** (`fonts/`) is embedded in every SVG, because GitHub shows them as images and an
  image cannot load a web font. It is licensed under the SIL Open Font License, in
  `fonts/OFL.txt`.
