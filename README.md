# Ilmek Yeni Yil

**A new-year blackletter, stitched and knitted, with Anatolian and new-year motifs.**

![Ilmek Yeni Yil](documentation/ilmekyeniyil.png)

İlmek Yeni Yıl (Turkish for "stitch" and "new year") sets blackletter (Textura) letters pixel by pixel, the way new-year greetings are embroidered on cloth and knitted into winter sweaters. It is a sibling of [Ilmek](https://github.com/serkankosemek-maker/ilmek), with its own letters and a set of motifs.

![Ilmek Yeni Yil Kanavice and Ilmek Yeni Yil Orgu](documentation/ilmekyeniyil-family.png)

## Family

| Family | Stitch |
|---|---|
| **Ilmek Yeni Yil Kanavice** (`Kanaviçe`) | every pixel is a cross stitch |
| **Ilmek Yeni Yil Orgu** (`Örgü`) | every pixel is a knitted V stitch, like a new-year sweater |

The family names inside the fonts are ASCII; "İlmek Yeni Yıl", "Kanaviçe" and "Örgü" are the Turkish spellings.

## Motifs

![Motifs](documentation/ilmekyeniyil-motifs.png)

Type a motif's name between two colons and the motif appears (`liga`). Add a `b` in front of the name and it becomes a border tile: tiles typed next to each other join into a seamless band. `:bant:` is a plain band.

| Motif | Name | Motif | Name |
|---|---|---|---|
| tree | `:cam:` | candle | `:mum:` |
| snowflake | `:kar:` | star | `:yildiz:` |
| pomegranate | `:nar:` | pine cone | `:kozalak:` |
| gift | `:hediye:` | eight-pointed star | `:sekizyildiz:` |
| bell | `:can:` | eye | `:baklava:` |
| snowman | `:kardan:` | ram's horn | `:koc:` |
| midnight clock | `:saat:` | wolf's track | `:kurtizi:` |

The motifs also have Private Use Area code points (U+E000–E00D, border tiles U+E100–E10D, plain band U+E1FF) for apps without ligatures; `documentation/MOTIFLER.txt` lists them ready to copy and paste.

## Specs

- Blackletter; cap height 1536 and x-height 1024 units of a 2048-unit em; default line height 1.25 em
- A display face for greeting cards, posters, packaging and embroidery patterns; best at 32 px and larger
- Latin: Turkish and all Western, Central and Eastern European alphabets (GF Latin Core), plus 14 combining marks
- OpenType: `liga` (motifs), `ccmp`, `mark`, `mkmk`

## Building

The letters and motifs are defined pixel by pixel in Python (`sources/glifler.py`, `sources/motifler.py`); `sources/ilmekyeniyil.py` stitches every pixel and builds both fonts. Every build gives byte-identical fonts.

```
cd sources
pip install -r requirements.txt
python ilmekyeniyil.py ../fonts   # writes fonts/ttf and fonts/woff2
```

### UFO sources

`sources/ufo/` holds editable UFO sources for both fonts, for font editors and for the Google Fonts toolchain. They are generated from the Python sources by `sources/ufo.py`, which runs the build and exports every font with its exact OpenType feature code (`features.fea`), so the two never drift apart. Built with fontmake or gftools, the UFOs give the same glyphs, metrics, features and shaping as the Python build.

```
cd sources
python ufo.py ../fonts          # rebuilds the fonts and regenerates the UFO sources
gftools builder config.yaml     # builds the fonts from the UFO sources (Google Fonts toolchain)
```

## License

Copyright 2026 The Ilmek Yeni Yil Project Authors. This Font Software is licensed under the SIL Open Font License, Version 1.1 (see `OFL.txt`). The license is also available with a FAQ at https://openfontlicense.org

## Author

Serkan KÖSEMEK, Istanbul. More: [barkodyap.com/font](https://barkodyap.com/font)

---

**Türkçe:** İlmek Yeni Yıl, yılbaşı için gotik harflerle işlenmiş bir yazıdır: Kanaviçe'de her piksel bir çarpı işi, Örgü'de bir kazak ilmeğidir. İki nokta arasına motifin adını yazın (`:cam:`, `:nar:`, `:kar:`), motif çıksın; başına b eklerseniz (`:bcam:`) yan yana kesintisiz bordür olur. Ücretsizdir; SIL Open Font License 1.1 ile kişisel ve ticari işlerde kullanılabilir, değiştirilebilir ve dağıtılabilir.
