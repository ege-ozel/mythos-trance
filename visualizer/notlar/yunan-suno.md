# Yunan cildi: Suno promptları (2026-12-06)

Zeus'un promptu ve gerekçeleri: [zeus/suno.md](zeus/suno.md). Aşağıdakiler onun şablonundan türetildi, ilk denemeden sonra Zeus'ta yaptığımız gibi ayarlanır.

Kurallar (Zeus'tan): Style'da "uplifting, euphoric, supersaw, festival" yok (Suno'yu mainstage'e çekiyor); sanatçı adı yok; olumsuz ifadeler Style'da değil Exclude'da (kelimeyi çağırıyor); ruh hâli haşmet ve korku, majör ve neşeli değil; kick girişi net, bölümler belirgin (motorun güç eğrisi buna dayanıyor).

Süre: 3:40 teknik olarak sorun değil ama seride 7-8 dakikalık parçalar var. Hedef 5-6 dakika (Suno'da Extend). Zeus'un 3:40'lık hâli olduğu gibi kalıyor.

## Negatif prompt (Exclude styles): hepsi için

```text
vocals, lyrics, major key, happy, cheerful, euphoric, heroic, triumphant, nasal saw, thin buzzy leads, long intro, choir, choral, chant, rap, violin, bouzouki, folk, world music, commercial EDM, pop, uplifting trance, big room, mainstage, dubstep, trap, lo-fi
```

Tanrıya özel eklemeler (ortak listenin sonuna eklenir):

| Tanrı | Ek |
|---|---|
| Poseidon | `ambient drone only, sea shanty` |
| Hades | `cheerful bells, bright synths, epic melodic leads` |
| Hera | `romantic ballad` |
| Athena | `chaotic noise` |
| Apollon | `lounge, chill-out` |
| Artemis | `slow tempo, folk flute lead` |
| Ares | `soft pads only, ballad, epic melodic leads, uplifting melody` |
| Aphrodite | `romantic ballad, sweet, cute` |
| Hermes | `slow tempo, heavy distortion, epic melodic leads` |
| Hephaistos | `soft, ambient, cute, epic melodic leads` |
| Demeter | `cheerful pastoral, folk` |
| Dionysos | `drunken party, festival, epic melodic leads` |

## Lyrics alanı: hepsi için (5-6 dk, yalnız bölüm etiketleri)

```text
[Intro: short, 32 bars, kick enters early]
[Build: percussion rising, tension, filtered plucks]
[Drop: driving bassline, main groove]
[Main Theme: hypnotic minor-key lead and plucks]
[Breakdown: no kick, dark pads, sparse accents]
[Build: snare roll, rising dread]
[Drop 2: full force, main theme with heavy low brass]
[Breakdown 2: stripped back, single melody]
[Climax: blinding intensity, layered leads, everything at once]
[Outro: kick fades, drone]
```

## Style promptları

### Poseidon (140 BPM)

```text
melodic full-on psytrance, 140 BPM, instrumental, short intro, minor key, ancient Greek mythology, Poseidon lord of the sea, vast and crushing ocean power, awe and dread, ominous and relentless, punchy kick, rolling surging bassline like breaking waves, hypnotic layered synth leads in Phrygian dominant, warm round full-bodied saw plucks, deep sub swells like tidal surges, low horn calls, thundering war drums, rushing water and distant storm FX, dark cinematic pads, synth-driven, subtle sparse conch-like accents only in breakdowns
```

### Hades (148 BPM, dark forest psytrance)

```text
dark forest psytrance, 148 BPM, instrumental, minor key, ancient Greek mythology, Hades lord of the underworld, cold inescapable dread, organic and twisted atmospheres, deep rolling bassline, sparse eerie hollow lead melodies, tolling bell hits, whispering cavernous textures, evolving dark pads, detailed gritty percussion and layered FX, slow hypnotic evolution, deep sub drones
```

### Hera (140 BPM)

```text
melodic full-on psytrance, 140 BPM, instrumental, short intro, minor key, ancient Greek mythology, Hera queen of the gods, cold regal authority, jealous and fierce, tense, punchy kick, sharp rolling bassline, hypnotic layered synth leads in Phrygian dominant, bright metallic saw plucks, stately low brass, firm war drums, dark cinematic pads, synth-driven, subtle sparse harp accents only in breakdowns
```

### Athena (144 BPM)

```text
melodic full-on psytrance, 144 BPM, instrumental, short intro, minor key, ancient Greek mythology, Athena goddess of war strategy and wisdom, precise cold intelligence, disciplined and lethal, tense, punchy kick, tight rolling bassline, hypnotic sharp synth leads in Dorian minor, crisp metallic saw plucks, marching snares, measured low brass, dark cinematic pads, synth-driven, subtle sparse lyre accents only in breakdowns
```

### Apollon (144 BPM)

```text
melodic full-on psytrance, 144 BPM, instrumental, short intro, minor key, ancient Greek mythology, Apollo god of the sun and plague, blinding radiance that burns, terrible beauty, awe and dread, tense, punchy kick, driving bright rolling bassline, hypnotic layered synth leads in Phrygian dominant, shimmering saw plucks, harsh brass swells like a rising sun, war drums, dark cinematic pads, synth-driven, subtle sparse lyre accents only in breakdowns
```

### Artemis (146 BPM)

```text
melodic full-on psytrance, 146 BPM, instrumental, short intro, minor key, ancient Greek mythology, Artemis goddess of the hunt and moon, silent predator in the night forest, cold moonlight, fast and deadly, tense, punchy kick, fast rolling bassline, hypnotic silvery synth leads in Phrygian, fast saw plucks like arrows, soft low horns, night wind and distant howl FX, dark cinematic pads, synth-driven, subtle sparse flute accents only in breakdowns
```

### Ares (160 BPM, dark hi-tech psytrance)

```text
dark hi-tech psytrance, 160 BPM, instrumental, minor key, ancient Greek mythology, Ares god of war, raw bloodlust and brutality, relentless aggression, hard punchy kick, tight fast rolling bassline, aggressive distorted glitchy synth stabs, razor-sharp acid leads, mechanical percussion, pounding war-drum rolls, clashing metal and battle FX, dense claustrophobic sound design, minimal melody
```

### Aphrodite (138 BPM)

```text
melodic full-on psytrance, 138 BPM, instrumental, short intro, minor key, ancient Greek mythology, Aphrodite goddess of love and desire, dangerous seductive beauty, hypnotic and intoxicating, tense, punchy kick, smooth rolling bassline, hypnotic sensual synth leads in Phrygian dominant, warm round saw plucks, soft low brass, slow war drums, sea foam shimmer and whisper FX, dark cinematic pads, synth-driven, subtle sparse harp accents only in breakdowns
```

### Hermes (160 BPM, twisted hi-tech psytrance)

```text
twisted hi-tech psytrance, 160 BPM, instrumental, minor key, ancient Greek mythology, Hermes messenger of the gods, impossible speed, cunning and restless, tight punchy kick, quick bouncing bassline with syncopated runs, rapid playful glitch arpeggios, sharp detailed percussion, whooshing wind and speed FX, dark atmospheric pads, minimal melody
```

### Hephaistos (155 BPM, industrial dark psytrance)

```text
industrial dark psytrance, 155 BPM, instrumental, minor key, ancient Greek mythology, Hephaestus god of the forge and volcano, molten metal and crushing labour, heavy and relentless, heavy punchy kick, grinding distorted bassline, hammering anvil percussion, metallic clanks, machine rhythms, fire and furnace roar FX, evolving gritty textures, short repeating motif instead of a melody
```

### Demeter (136 BPM)

```text
melodic full-on psytrance, 136 BPM, instrumental, short intro, minor key, ancient Greek mythology, Demeter goddess of harvest and winter grief, mother's wrath that starves the world, solemn and unforgiving, tense, punchy kick, deep rolling bassline, hypnotic earthy synth leads in Dorian minor, warm round saw plucks, low drone pads, slow war drums, wind through dry fields FX, dark cinematic pads, synth-driven, subtle sparse reed accents only in breakdowns
```

### Dionysos (146 BPM, psychedelic psytrance)

```text
psychedelic twisted psytrance, 146 BPM, instrumental, minor key, ancient Greek mythology, Dionysus god of wine and ecstasy, frenzied madness, wild and unstable, dangerous, punchy kick, swaying bassline with off-beat grooves, squelchy twisting synth lines, hypnotic modulated leads, rhythmic tambourine-like percussion, deep sub drones, dark atmospheric pads
```

## Hangi tür neden (2026-12-06)

Kanalın çekirdeği melodik full-on; tanrıların karakterine göre beşi farklı türde:

| Tanrı | Tür | BPM | Neden |
|---|---|---|---|
| Hades | dark forest | 148 | Organik, boşluklu, ürkütücü atmosfer; melodi az |
| Ares | dark hi-tech | 160 | Sert, hızlı, makineleşmiş; melodi neredeyse yok |
| Hephaistos | industrial dark | 155 | Demirhane vuruşları, metalik, ağır |
| Hermes | twisted hi-tech | 160 | Hız, zıplayan bas, oyunbaz arp |
| Dionysos | psychedelic twisted | 146 | Kayan ritim, çılgınlık, dengesiz |

BPM'i 160'ın üstüne çıkarmadık: motorun vuruş algısı vuruşlar arası en az 0,34 sn arıyor (160 BPM'de vuruş 0,375 sn).
Melodi azalınca bile kick girişi, drop'lar ve aralar net olmalı; güç eğrisi ve gürlük hesabı buna dayanıyor.

## Psytrance türleri (kısa sözlük)

Resmî bir sınıflandırma yok; adlar plak şirketleri, DJ'ler, festival sahne programcıları ve dinleyiciler arasında yerleşti, sınırlar bulanık. Yaklaşık BPM:

- **Goa trance** (1990'lar, 135-145): ilk dalga, melodik, Hint esintili.
- **Progressive** (128-138): daha yavaş, kademeli kurulum, bas ağırlıklı, yumuşak.
- **Full-on** (140-148): parlak, enerjik, melodik, belirgin bas ve lead; "gündüz" havası.
- **Suomi / psychedelic** (140-150): Finlandiya kökenli, kıvrımlı, tuhaf sesler, bas oyunları.
- **Twilight** (142-150): full-on ile dark arası, loş, gizemli; akşam saati.
- **Night time / dark** (148-158): karanlık, boşluklu, gerilimli; gece yarısı havası.
- **Forest** (140-155): organik, doğa sesleri, derin atmosfer, karanlık ormana benzer.
- **Hi-tech** (160-180): çok hızlı, sıkı, metalik, keskin ses tasarımı, az melodi.
- **Zenonesque**: hi-tech'in sert, gürültülü, çarpık bir kolu.
- **Morning / daytime** gibi adlar tür değil, festivaldeki saat dilimi: sabah daha yumuşak ve hafif, gündüz enerjik full-on, gece dark ve forest.

Suno bu etiketleri eğitim verisindeki kullanımdan tanıyor; hepsine aynı doğrulukla yanıt vermiyor. Uygulamada en güvenilir olanlar "full-on", "progressive", "dark psytrance", "forest psytrance", "hi-tech psytrance".
