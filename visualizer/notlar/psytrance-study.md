# Better songs: psytrance study (2026-12-12)

Goal (user): professional, groovy psytrance, not easygoing, no anthem trance. Problems they hear: weak arrangement and AI-sounding sounds. References they like: **Erlik** and **Hermes**. Weak example: **Kuyaş** 1:50-2:30 and about 3:20 sound like a trance anthem (its intro is good).

## Why Erlik and Hermes may work

| | Erlik | Hermes | Other Turkic tracks |
|---|---|---|---|
| Made how | Suno stems rebuilt in Ableton: own intro kick, chopped section (bars 48-68), some sung parts; one take used a Persona | One Suno v6 take, untouched | One Suno file + risers + mastering |
| Length | 8.1 min, many short breaks and returns | 4.0 min | 4.0-7.1 min, several with long unchanged stretches |
| Top end (>8 kHz) | -15 dB | -23 dB | -17 to -24 dB |

- Brightness is **not** the marker: Hermes is dark and still good.
- The groove grid on full mixes cannot separate good from weak (rolling 16th bass everywhere). Stems are needed to compare groove.
- CLAP (a mood-scoring model) was tried and dropped: it only partly matched the user's ears.
- Hermes used the same bare section labels as the weaker drafts, so labels alone are not the cause.

## What causes what

**Likely the prompt** (untested): "uplifting" in the Kuyaş and Ülgen draft names; "melodic", "layered synth leads", "main theme", "climax" inviting anthem melodies; no bass or hat pattern described; long god descriptions taking room from sound and groove; sections without bar counts or what changes.

**Production, not the prompt:** picking the best of several takes; replacing a bad section; rebuilding from stems (as with Erlik); own kick; cutting and reordering parts.

## Wider comparison (2026-12-13)

20 reference tracks (`Desktop\Reference Music`: Ace Ventura & Astrix, Verthsin, Ovnimoon, Globular, Major7, Vegas, Porat), Glorific Misery (MIX export), Inner World (`R3-full`, 12-12), Hermes, Erlik and 11 other god tracks. Numbers per track: [psytrance-study.csv](psytrance-study.csv). Medians:

| | References | Yours (2) | Erlik + Hermes | Other gods (11) |
|---|---|---|---|---|
| Length, min | 7.9 | 6.7 | 6.1 | 4.4 |
| Longest break, bars | 30 | 11 | 15 | 15 |
| First kick, s | 46 | 11 | 25 | 7 |
| Change between 8-bar phrases, dB | 4.5 | 4.1 | 3.9 | 3.2 |
| Low-mid 150-500 Hz, dB of total | -11 | -10 | -8.5 | -9 |
| Highs above 8 kHz, dB of total | -20.5 | -20.5 | -19.5 | -20 |

- **Weak Turkic tracks barely stop:** the longest break in Kuyaş, Ülgen, Kayra Han and Yel Ana is 4-6 bars, and their phrases change little (2.0-2.7 dB). This fits the arrangement complaint.
- References give breaks much more room and change more from phrase to phrase. They are DJ releases, so their long intros need not be copied.
- Brightness does not separate the groups.
- These are measurements of energy and tone only. They do not judge groove, melody or AI sound.

## After the first test (user's ears, 2026-12-13)

- "Kuyaş test 1" sounds **very similar to Hermes**: that is a problem. Every god needs its own identity.
- Also liked in Suno: the first Hades; the second Athena, Ares, Dionysos, Artemis and Aphrodite. Hades needs more energy or brightness in everything except kick and bass (the mix may be enough).
- Athena, Artemis and Aphrodite used "melodic full-on" prompts, so "melodic" alone is not what causes the anthem. The earlier guess was too broad.
- So the template needs a **signature slot** per god, filled differently each time: subgenre and BPM, bass behaviour, lead voice, percussion instrument, space. Do not reuse Kuyaş's "acid riff, zap fills, hypnotic" wording for the next god. Kuyaş itself needs its own signature.
- For Hades, try adding: `bright upfront percussion and textures, energetic`.

## The liked takes, measured (2026-12-13)

MP3s in `MYTHOLOGY\Greek Mythology\liked takes\` (Hades, Athena, Ares, Dionysos, Artemis, Aphrodite), grouped with Hermes and Erlik as "liked" (8), against the 11 other god tracks.

| Median | Liked (8) | Other gods (11) | References (20) |
|---|---|---|---|
| Change between 8-bar phrases, dB | 4.35 | 3.2 | 4.5 |
| Phrases that barely change, % | 12 | 22 | 34 |
| Longest break, bars | 17 | 15 | 30 |
| Length, min | 4.0 | 4.4 | 7.9 |

- The liked takes **change more from phrase to phrase**, about as much as the references. This is the clearest difference so far.
- Break length and track length do not separate liked from the rest, so those are not what makes them good.
- **Hades is the darkest of everything measured** (highs above 8 kHz -31 dB; other liked takes -15 to -26). This agrees with the wish for more brightness: try a high shelf on all but kick and bass before changing the prompt.
- Tempos of liked takes run 139-154 (median 146): faster gods are welcome.
- Small sample; numbers describe energy and tone, not groove or sound quality.

## Kuyaş, second prompt: its own identity (2026-12-13)

Signature: 145 BPM bright full-on; galloping bass that turns to triplets after breaks; shaman frame drum; metallic FM bell pulse like a pulsar; solar flare noise; wide bright highs. None of the Hermes wording (glitch, zaps, acid, hypnotic, dark pads).

**Style**

```text
full-on psytrance, 145 BPM, instrumental, minor key, blazing sun and dying star, bright and fierce, punchy kick, galloping bassline that switches to triplets after each break, shaman frame drum patterns over crisp open hi-hats, short metallic FM bell sequence pulsing like a pulsar, sizzling resonant filter sweeps, solar flare noise bursts, shimmering wide highs, something new every 16 bars, bare groove sections against huge airy breaks
```

**Exclude**

```text
vocals, lyrics, choir, anthem, uplifting trance, euphoric, supersaw lead, big emotional melody, epic melodic leads, heroic, triumphant, major key, happy, big room, mainstage, festival, commercial EDM, pop, long intro, glitch edits, hi-tech psytrance, dark forest
```

**Lyrics**

```text
[Intro: 24 bars, shimmering heat and frame drum, kick enters early]
[Groove: 16 bars, kick and galloping bass, open hats]
[Pulse: 16 bars, metallic bell sequence enters, filter opening]
[Break: 12 bars, no kick, airy highs, lone frame drum]
[Build: 8 bars, rising flare noise, one bar of silence]
[Drop: 32 bars, triplet bass, frame drum and bells together]
[Strip back: 16 bars, kick, bass and frame drum only]
[Break: 16 bars, bells slow and far, no melody]
[Final drop: 32 bars, gallop returns, brightest point, flare bursts]
[Outro: 16 bars, bells fade, kick and bass filtering down]
```

## Poseidon, own identity (2026-12-13, two takes "Poseidon test 1", not yet listened to)

**Style**

```text
full-on psytrance, 140 BPM, instrumental, minor key, Phrygian dominant, stormy open ocean, vast and crushing, modern elegant composition, deep punchy kick, rolling bassline that swells and pulls back like waves, big low tom drums, crisp wet shaker and open hi-hat groove, three-note trident motif on a liquid resonant synth, dripping water-drop plucks, distant conch horn calls, crashing surf noise sweeps, shimmering spray in the highs, something new every 16 bars, dry groove sections against huge underwater breaks
```

**Exclude:** template list plus `glitch edits, hi-tech psytrance, sea shanty, ambient drone only, baglama, folk song`

**Lyrics:** Intro 24 (surf, water drops, conch) / Groove 16 (kick, wave bass) / Swell 16 (toms, shakers) / Trident 16 (three-note motif) / Break 12 (underwater, conch) / Build 8 / Drop 32 (triplet surges) / Strip back 16 / Break 16 (drops answer motif) / Final drop 32 (motif an octave higher) / Outro 16.

"Poseidon test 1": good (user). Then two takes "Poseidon test 2": style adds `roaring waterfall rushes, sharp water splash hits on transitions and offbeats`, and the section lines add waterfall and splashes (same Exclude). Not yet listened to.

The current Poseidon video was made with the old track; a new track means a new render.

## Status per god (2026-12-13)

| God | Liked take | Open |
|---|---|---|
| Poseidon | "Poseidon test 1", 4:29 (thumbs-up in Suno) | user said "the second Poseidon": confirm it is this one and not test 2 |
| Kuyaş | test 2, 4:02 (thumbs-up) so far | test 5: not bad; "Kuyaş test 6" (Cover) and "test 7" (same prompts, no Cover) to listen to |
| Hades | "Hades metal 1", first take (user: good) | fallback: first Hades take (4:14) |
| Athena, Ares, Dionysos, Artemis, Aphrodite | second take of 2026-12-06 | |
| Hermes | 3:59 take | |
| Kayra Han | "Kayra Han test 1", 4:07 take (thumbs-up in Suno) | |
| Ülgen | "Ülgen test 1", second take, 3:47 (user: good) | |
| Yel Ana | hybrid of the two "Yel Ana test 1" takes: 2:42-3:00 (4:17 take), 3:03 onward (4:13 take) | edit later; times from the user's titles in Suno |
| Tengri | "Tengri test 1", 4:29 take, 0:00-2:10 (user's title in Suno) | maybe hybridize with the current Tengri track on the PC |
| Tulpar | the current track, `Turkish Mythology\9.Tulpar.wav` (user: good) | keep it |
| Asena | hybrid of the two "Asena test 1" takes (4:07, 4:00) | edit later; parts not yet said. Old "woman yeni" (7:59) starts singing after 4 min |
| Ay Ata | none yet | "Ay Ata test 1" to listen to |
| Kızagan, Mergen | none yet | user will check them in Suno first |
| Umay | the current track, `Turkish Mythology\5.Umay.wav` (user: good) | keep it; "Umay test 1" not needed |
| Erlik | the current track (ticked by the user 2026-12-14) | keep it |
| Zeus | "Zeus' Wrath" (user: good) | |
| Hera | "Hera test 1", second take (user: good, "I guess") | |
| Apollon | "Apollon test 1", second take (user: good) | |
| Demeter | "Demeter test 1", second take (user: good) | |
| Hephaistos | none yet (test 1: groove good, sounds AI) | "Hephaistos anvil 1", first take for now (user: good) | later a hybrid edit: user likes 1:20 and 1:30 of the second take a lot |

## Hades with modern metal (2026-12-13, two takes "Hades metal 1", user: good)

Suno **Cover** of the liked Hades take (4:14), Audio Influence 56%, instrumental.

**Style**

```text
dark forest psytrance fused with modern metal, instrumental, 148 BPM, deep rolling psytrance bassline and punchy kick in front, tight palm-muted down-tuned guitar chugs locked to the kick, syncopated djent accents, modern clean heavy production, sparse hollow lead motifs, tolling bells, bright crisp hats and sharp metallic hits for energy, cold underworld atmosphere, dry groove sections against dark breaks
```

**Exclude adds:** `growls, screams, guitar solo, classic rock, nu metal, power metal, symphonic metal, orchestral`

## Hera, own identity (2026-12-13, two takes "Hera test 1", not yet listened to)

Signature: 142 BPM progressive groove; strutting syncopated bass with gaps and ghost notes; finger cymbals, tambourine, rim clicks; plucked lyre with dub echo; peacock-cry synth; shimmering arpeggios for the many eyes. Suno v6, Weirdness and Style Influence 50%, Duration Auto.

**Style**

```text
groovy progressive psytrance, 142 BPM, instrumental, minor key, harmonic minor, proud and elegant queen of the gods, cold jealous tension, modern refined production, tight deep punchy kick, strutting syncopated bassline with sharp gaps and ghost notes, crisp finger cymbals, tambourine and snappy rim clicks over open hi-hats, short plucked lyre motif answered by its own dub echo, peacock-cry resonant synth calls, iridescent shimmering granular arpeggios fanning wide across the stereo field, golden metallic accents, something new every 16 bars, dry groove sections against huge glassy breaks
```

**Exclude:** template list plus `glitch edits, hi-tech psytrance, dark forest, acid, guitar, orchestral, folk song, wedding music`

**Lyrics:** Intro 24 (cymbals, shimmer) / Groove 16 / Lyre 16 / Break 12 (peacock cry) / Build 8 / Drop 32 / Strip back 16 / Groove 16 (ghost notes) / Break 16 (slow lyre) / Final drop 32 (motif an octave higher) / Outro 16.

## Apollon, own identity (2026-12-13, two takes "Apollon test 1", not yet listened to)

Signature: 146 BPM goa-influenced morning, Dorian; offbeat bass that rolls in the drops; bowstring snaps and arrow whooshes (the archer); two crystal pluck sequences in call and response (the oracle). Same Suno settings.

**Style**

```text
goa-influenced morning psytrance, 146 BPM, instrumental, minor key, Dorian mode, clear cold daylight over the oracle of Delphi, precise and radiant, elegant modern production, snappy tight kick, offbeat bouncing bassline that turns into rolling sixteenths in the drops, taut bowstring snaps as percussion, arrow whoosh transitions, crisp ride and tight closed hats, interlocking crystalline pluck sequences in call and response that grow one note at a time, bell-clear resonant stabs, glassy oracle shimmer, something new every 16 bars, dry groove sections against clear spacious breaks
```

**Exclude:** template list plus `glitch edits, hi-tech psytrance, dark forest, acid, guitar, orchestral, folk song, finger cymbals, harp glissando`

**Lyrics:** Intro 24 / Groove 16 (bowstring snaps) / Sequence 16 / Break 12 (arrow whoosh) / Build 8 / Drop 32 / Strip back 16 / Groove 16 / Break 16 (one sequence) / Final drop 32 (both interlocked) / Outro 16.

## Demeter, own identity (2026-12-13, two takes "Demeter test 1", not yet listened to)

Signature: 138 BPM organic progressive, Aeolian; swinging bouncing bass; log drum, hand drums, seed shakers, scythe swishes (harvest); kalimba and wooden mallets; pan flute only in breaks; winter-then-spring arc. Same Suno settings.

**Style**

```text
organic progressive psytrance, 138 BPM, instrumental, minor key, Aeolian mode, harvest earth and turning seasons, warm, grounded, bittersweet, modern elegant production, round punchy kick, deep bouncing bassline with a lazy swing that tightens in the drops, wooden log drum and hand drums, dry seed shakers like grain, scythe swish transitions, short hypnotic kalimba and wooden mallet pattern, sparse breathy pan flute phrases only in the breaks, soil-deep sub swells, something new every 16 bars, dry groove sections against wide open field breaks
```

**Exclude:** template list plus `glitch edits, hi-tech psytrance, dark forest, acid, guitar, orchestral, folk song, new age, ambient drone only, tribal chant, afro house`

**Lyrics:** Intro 24 / Groove 16 (log drum) / Kalimba 16 / Break 12 (pan flute) / Build 8 / Drop 32 / Strip back 16 / Groove 16 (hand drum) / Break 16 (winter) / Final drop 32 (spring) / Outro 16.

## Hephaistos, own identity (2026-12-13, two takes "Hephaistos test 1", not yet listened to)

Signature: 143 BPM forge full-on, Locrian; limping syncopated bass (the lame smith) that rolls in the drops; anvil and hammer three-against-four; bellows, bronze gears, steam; molten squelch riff. No guitar (that is Hades). Same Suno settings.

**Style**

```text
forge psytrance, driving full-on, 143 BPM, instrumental, minor key, Locrian colour, volcanic forge of the smith god, molten and mechanical, heavy and precise, modern clean production, hard round punchy kick, limping syncopated bassline that locks into full rolling sixteenths in the drops, tuned anvil and hammer strikes in three-against-four patterns, bellows breathing as rhythm, ticking bronze gears, steam hiss transitions, short squelching molten synth riff, glowing sub pressure, something new every 16 bars, dry groove sections against cavernous furnace breaks
```

**Exclude:** template list plus `glitch edits, hi-tech psytrance, dark forest, guitar, metal band, orchestral, folk song, industrial noise, distorted kick, hard techno`

**Lyrics:** Intro 24 (bellows, anvil) / Groove 16 / Gears 16 / Break 12 (molten) / Build 8 / Drop 32 / Strip back 16 / Groove 16 / Break 16 (furnace) / Final drop 32 / Outro 16.

## Hephaistos, horns (2026-12-13, two takes "Hephaistos horns 1", not yet listened to)

User on "Hephaistos test 1" (the 3:47 take): feels very AI; groove, kick and bass are good; bridges need rising energy with cinematic brass / horns. Never put film, song or artist names in a Suno prompt.

Suno **Cover** of that take, Audio Influence 55%.

**Style**

```text
forge psytrance, driving full-on, 143 BPM, instrumental, minor key, hard round punchy kick, limping syncopated bassline rolling into full sixteenths in the drops, dark cinematic film-score horns and low brass in the bridges, rising brass ostinato that climbs in pitch and intensity into each drop, deep war drums under the build, tuned anvil strikes used sparingly, tight dry percussion, modern clean organic mix, natural dynamics, restrained effects, dry groove sections against huge rising bridges
```

**Exclude:** as test 1 without `orchestral` and `epic melodic leads, heroic, triumphant`, plus `chant, cartoon sound effects, strings solo`

**Lyrics:** two horn bridges (16 and 24 bars) rising into the drops.

## Hephaistos, fewer horns (2026-12-13, two takes "Hephaistos horns 2", not yet listened to)

User on "horns 1": far too many horns; wants them only as passing passages. Same Cover source and Audio Influence 55%. Style now says `short synth riff as the lead, only brief passing cinematic horn swells in the transitions, horns rise for a few bars and disappear, drops without brass, groove-led arrangement`; Exclude adds `brass lead, constant horns, fanfare, orchestral arrangement`; horns only in two 8-bar passages.

## Hephaistos, anvil and metallic 16ths (2026-12-13, two takes "Hephaistos anvil 1", not yet listened to)

User: rethink; anvil sounds and metallic 16th sequences are needed. Same Cover source (test 1, 3:47), Audio Influence 45%.

**Style**

```text
forge psytrance, driving full-on, 143 BPM, instrumental, minor key, hard round punchy kick, limping syncopated bassline rolling into full sixteenths in the drops, loud clear blacksmith anvil strikes as the signature sound, ringing hammered steel with natural metallic decay, hypnotic metallic 16th-note synth sequences with FM bronze timbre, shifting accents and opening filter, two sequences interlocking like gears, anvil and hammer in three-against-four patterns, tight dry drums, modern clean mix, something new every 16 bars, dry groove sections against short dark breaks
```

**Exclude:** as horns 2, plus `long melodies, pads, strings`

**Lyrics:** anvil from the intro on; first sequence at section 3, second at section 8, both together in the final drop; one short horn swell in the first break only.

## Kuyaş, Cover with şelpe (2026-12-13, two takes "Kuyaş test 5", not yet listened to)

User on test 4, first take: good but a bit very different, not sure. So: **Cover** of the liked test 2 (4:02, thumbs-up), Audio Influence 65%. Style is test 2's plus `subtle acoustic baglama in selpe fingerstyle tapping, soft percussive string slaps and ringing harmonics woven behind the bells`; Exclude as test 4; bağlama added to the Intro, Break, Drop, second Break and Final drop lines.

## Kuyaş, serious acoustic bağlama (2026-12-13, two takes "Kuyaş test 6", not yet listened to)

User on test 5: not bad, can do better: a serious, acoustic, non-electro bağlama (they named a reference artist; never put the name in a prompt), but keep the track's mood and do not push the seriousness too far. Cover of test 2 (4:02), Audio Influence 65%.

**Style**

```text
full-on psytrance, 145 BPM, instrumental, minor key, blazing sun and dying star, bright and fierce, punchy kick, galloping bassline that switches to triplets after each break, shaman frame drum patterns over crisp open hi-hats, short metallic FM bell sequence pulsing like a pulsar, sincere serious acoustic baglama in the breaks, warm woody long-neck saz, natural unplugged sound, calm spacious modal phrases, gentle slides, restrained playing, sizzling resonant filter sweeps, solar flare noise bursts, shimmering wide highs, something new every 16 bars, bare groove sections against huge airy breaks
```

**Exclude:** as test 4, with `folk dance, electric saz, synthetic baglama, fast busy picking` in place of `folk song`

## Kuyaş, same prompts without Cover (2026-12-13, two takes "Kuyaş test 7", not yet listened to)

User: do not cover, run the last prompts directly. Test 6's Style, Lyrics and Exclude as a fresh generation.

## Kayra Han, own identity (2026-12-13, two takes "Kayra Han test 1", not yet listened to)

Signature: 140 BPM deep full-on, Aeolian; rolling bass with low octave drops; shaman frame drum and wooden creaks (the tree); golden bell motif growing from three notes to nine (the nine branches); low bowed kopuz only in the breaks; long towering breaks (the old track barely stops). Kuyaş stays on test 2 until tests 6 and 7 are judged.

**Style**

```text
deep full-on psytrance, 140 BPM, instrumental, minor key, Aeolian mode, creator sky god and the golden world tree, vast, ancient and commanding, calm power, modern elegant production, heavy round punchy kick, deep rolling bassline with low octave drops, big shaman frame drum patterns, dry wooden creaks and crisp open hi-hats, golden struck bell motif that starts with three notes and grows to nine, low bowed kopuz drone only in the breaks, warm golden shimmer, slowly branching layers, something new every 16 bars, dry groove sections against huge towering breaks
```

**Exclude:** template list plus `throat singing, glitch edits, hi-tech psytrance, dark forest, acid, baglama, zurna, turku, folk song, folk dance, orchestral, ambient drone only`

**Lyrics:** Intro 24 (drone, frame drum, three bells) / Groove 16 / Roots 16 / Motif 16 (five notes) / Break 16 (kopuz) / Build 8 / Drop 32 (seven notes) / Strip back 16 / Break 16 / Final drop 32 (nine notes) / Outro 16.

## Ülgen, own identity (2026-12-14, two takes "Ülgen test 1", not yet listened to)

Signature: 144 BPM bright full-on, Dorian; offbeat bass that rolls in the drops; jaw harp groove as the lead voice; thunder toms and lightning crackle; spiralling phaser sequence (the turning suns).

**Style**

```text
bright full-on psytrance, 144 BPM, instrumental, minor key, Dorian mode, benevolent sky god on the golden mountain, white lightning and turning suns, clear, powerful and dignified, modern elegant production, crisp punchy kick, bouncing offbeat bassline that becomes rolling sixteenths in the drops, rhythmic jaw harp groove as the lead voice, tight twanging overtones locked to the bass, rolling thunder toms, dry electric crackle percussion, spiralling phaser sequence like a turning sun, white-hot shimmering highs, something new every 16 bars, dry groove sections against huge open sky breaks
```

**Exclude:** as Kayra Han plus `comic cartoon sounds`

**Lyrics:** Intro 24 (thunder, one twang) / Groove 16 / Jaw harp 16 / Spiral 16 / Break 16 / Build 8 / Drop 32 / Strip back 16 / Break 16 (spiral alone) / Final drop 32 (both) / Outro 16.

## Yel Ana, own identity (2026-12-14, two takes "Yel Ana test 1", not yet listened to)

Signature: 142 BPM flowing full-on, Phrygian; swinging bass with gust-like gaps; whirling bullroarer as the rhythmic signature; wind swells, shakers, panning arpeggios; kaval only in the breaks.

**Style**

```text
flowing full-on psytrance, 142 BPM, instrumental, minor key, Phrygian mode, goddess of the winds on the open steppe, swift, airy and untamed, graceful but strong, modern elegant production, snappy light punchy kick, swinging rolling bassline with sudden gaps like gusts of wind, whirling wooden bullroarer as a rhythmic signature, rushing filtered wind swells in time with the groove, dry seed shakers and crisp hats, fluttering fast arpeggios panning across the stereo field, wooden wind chimes, breathy kaval flute phrases only in the breaks, something new every 16 bars, dry groove sections against vast windswept breaks
```

**Exclude:** as Kayra Han plus `new age, jaw harp`

**Lyrics:** Intro 24 (wind, bullroarer) / Groove 16 / Gusts 16 / Flutter 16 / Break 16 (kaval, chimes) / Build 8 / Drop 32 / Strip back 16 / Break 16 / Final drop 32 (storm) / Outro 16.

## Tengri, own identity (2026-12-14, two takes "Tengri test 1", not yet listened to)

Signature: 138 BPM deep progressive, Aeolian; heartbeat bass; two giant war drums answering each other; iron shaman bells and rattles; one wide analog sequence with vowel-like overtone sweeps; sky drone and an eagle cry. No flute, no golden bells (those are Yel Ana and Kayra Han).

**Style**

```text
deep progressive psytrance, 138 BPM, instrumental, minor key, Aeolian mode, Tengri the eternal blue sky above the endless steppe, immense, still and sovereign, sacred but not triumphant, modern elegant production, huge round kick, deep rolling bassline with a double heartbeat accent, two giant war drums answering each other, iron shaman bells and rattles, one wide resonant analog sequence with vowel-like overtone sweeps opening slowly like the horizon, long held sky drone, a lone eagle cry, clear airy highs, something new every 16 bars, dry groove sections against immense open breaks
```

**Exclude:** as Kayra Han plus `new age, jaw harp, flute, golden bells`

**Lyrics:** Intro 24 (drone, war drums, eagle) / Groove 16 / Drums 16 / Horizon 16 / Break 16 / Build 8 / Drop 32 / Strip back 16 / Break 16 / Final drop 32 / Outro 16.

## Umay, own identity (2026-12-14, two takes "Umay test 1", not yet listened to)

Signature: 140 BPM warm progressive, Aeolian; rocking swaying bass; finger-tapped hand drums; lullaby-like motif on glass marimba that changes a note each time; swan wing whooshes, crystal bowls.

**Style**

```text
warm progressive psytrance, 140 BPM, instrumental, minor key, Aeolian mode, Umay the mother goddess guarding the newborn, silver light and white swan wings, tender but strong, protective, modern elegant production, soft-edged deep punchy kick, rocking swaying rolling bassline, finger-tapped hand drums and silky shakers, short lullaby-like rocking motif on warm glass marimba that changes one note each time, swan wing whoosh transitions, silver shimmer and crystal bowl swells, fine airy highs, something new every 16 bars, dry groove sections against warm floating breaks
```

**Exclude:** as Kayra Han plus `new age, jaw harp, war drums, children voices`

**Lyrics:** Intro 24 / Groove 16 / Hands 16 / Cradle 16 / Break 16 / Build 8 / Drop 32 / Strip back 16 / Break 16 / Final drop 32 / Outro 16.

## Asena, from the old prompt (2026-12-14, two takes "Asena test 1", not yet listened to)

Old prompt ("MYTHOS - 10. ASENA - woman yeni", cover) asked for female warrior chants and ritual chanting and also "no vocals": likely why it sings. Kept: dark hypnotic tribal, D Phrygian, 138 BPM, woman-like wolf howl, growling bass, heartbeat drum, haunting motif, steppe wind. Dropped: all chants.

**Style**

```text
dark hypnotic tribal psytrance, 138 BPM, instrumental, D Phrygian, Asena the she-wolf guide of the ancestors on the night steppe, primal, fierce and watchful, modern clean heavy production, deep punchy kick, growling rolling psytrance bassline with syncopated snarls, tribal heartbeat drum and large frame drums, dry paw-step percussion, a single woman-like wolf howl as the signature sound, short haunting minor motif with deep ancestral memory, howling steppe wind, sharp crisp hats and tense risers, something new every 16 bars, dry hypnotic groove sections against dark open breaks
```

**Exclude:** template list plus `singing, spoken words, chant, female vocals, warrior shouts, throat singing, glitch edits, hi-tech psytrance, acid, baglama, zurna, turku, folk song, folk dance, orchestral, ambient drone only, new age, jaw harp`

**Lyrics:** Intro 24 (howl, wind, heartbeat) / Groove 16 / Pack 16 / Trail 16 / Break 16 / Build 8 / Drop 32 / Strip back 16 / Break 16 / Final drop 32 / Outro 16.

## Ay Ata, own identity (2026-12-14, two takes "Ay Ata test 1", not yet listened to)

Signature: 136 BPM nocturnal progressive with dub space; offbeat bass that rolls in the drops; woodblock; dub stabs with long echo; a pulsing sine sequence that waxes and wanes like moon phases; reversed swells.

**Style**

```text
nocturnal progressive psytrance with dub space, 136 BPM, instrumental, minor key, Ay Ata the moon father watching over the sleeping steppe, cool silver night, calm, mysterious and groovy, modern deep production, rounded punchy kick, syncopated offbeat deep bassline that rolls in the drops, dry woodblock and crisp shakers, dark dub chord stabs with long echo, pulsing sine sequence that waxes and wanes with the filter like moon phases, reversed swell transitions, glassy bowed tones only in the breaks, silver highs, something new every 16 bars, dry groove sections against wide moonlit breaks
```

**Exclude:** as Kayra Han plus `singing, spoken words, chant, new age, jaw harp, war drums, golden bells, flute`

**Lyrics:** Intro 24 / Groove 16 / Tide 16 / Phases 16 / Break 16 / Build 8 / Drop 32 / Strip back 16 / Break 16 / Final drop 32 / Outro 16.

## Locked tracks and Kızagan (2026-12-14)

User: everything in `Turkish Mythology\0.Claude Prompt outs` is **locked** (Tengri, Kayra Han, Ülgen x2, Kuyaş, Umay, Ay Ata, Yel Ana, Mergen, Tulpar, Asena, Albastı remix). Albastı: the remix (3:22) and "enstrümantal" (7:59) are both good, some voices and sounds smell of AI. User: **keep the new takes too** (and the hybrid ideas), alongside the locked files.

"Kızagan test 1" (two takes, not yet listened to): 148 BPM, E Phrygian, galloping bass, horse hooves, iron spear and shield clashes, snarling saw riff. Exclude as the others plus `war cries, guitar, metal band`.

## Arrangement rules from the course (E-Clip Psychedelic Tips Vol.2, videos 2.3, 2.4)

One producer's way. Take the structure, not the lead sound (he calls his "trancy" and the track festival music).

- Something new or changed every 16 bars.
- Alternate atmospheric "scenes" with dry, groove-only sections.
- Modern form: three parts split by breaks, each with a different bass groove (rolling, triplet or off-beat, then heavy).
- Before dropping to kick and bass only, close the filter for a few bars.
- A full stop of about a bar before a new section.
- Speed feel: lower the hats on some 16th positions so others stand out.
- Mark changes with a small hit (bass stab, deep boom). Change a sound when it returns.

## Template

**Style** (under 1000 characters): `<subgenre> psytrance, <BPM> BPM, instrumental, minor key, hypnotic and driving, <kick>, <bass pattern and how it changes>, <hats and percussion>, <one short riff, few notes>, <fills>, <one short image from the god>, dry groove sections contrasting with wide atmospheric breaks`

**Exclude:** `vocals, lyrics, choir, anthem, uplifting trance, euphoric, supersaw lead, big emotional melody, epic melodic leads, heroic, triumphant, major key, happy, big room, mainstage, festival, commercial EDM, pop, long intro`

**Lyrics:** one line per section with bar count and the one thing that changes. No "theme" or "climax".

## Test prompt: Kuyaş

**Style**

```text
dark progressive psytrance, 140 BPM, instrumental, minor key, hypnotic and driving, tight punchy kick, rolling 16th-note bassline locked to the kick with syncopated variations after each break, crisp off-beat open hi-hat and accented 16th hats, organic percussion, short dry acid riff of four notes repeating around the root, glitchy zap fills, scorching solar atmosphere, low drones, dry groove sections contrasting with wide atmospheric breaks
```

**Exclude:** as in the template.

**Lyrics**

```text
[Intro: 32 bars, atmosphere and percussion, kick enters early, no melody]
[Groove: 16 bars, kick and rolling bass only, dry]
[Groove: 16 bars, off-beat hats and percussion join]
[Riff: 16 bars, four-note riff, filter slowly opening]
[Break: 16 bars, no kick, dark pad, riff filtered]
[Build: 8 bars, snare roll, one bar of silence]
[Drop: 32 bars, new syncopated bass pattern, zap fills]
[Strip back: 16 bars, kick and bass only]
[Break: 16 bars, atmosphere, no melody]
[Final drop: 32 bars, riff returns with a new percussion layer]
[Outro: 16 bars, kick and bass filtering down]
```

**How to try it:** make 4 takes. Listen for: anthem anywhere (yes/no), bass groove after each break, anything AI-sounding (note the time). Then the same prompt with a Persona made from Hermes, to hear what the Persona changes. Suno may shorten the structure; use Extend if so.

## Runs

- 2026-12-13: two takes, "Kuyaş test 1", Suno v6, the prompt above (Weirdness and Style Influence 50%, Duration Auto). Result: too similar to Hermes (see below).
- 2026-12-13: two takes, "Kuyaş test 2", Suno v6, the second prompt, same settings. Result (user): "so much better", close to locking Kuyaş.
- 2026-12-13: two takes, "Kuyaş test 3": the second prompt plus `tight plucked Turkish baglama saz riff locked to the groove, brief sharp zurna calls only at the peaks` (after the bell sequence); bağlama added to the Intro, Break, Drop and second Break lines, `short zurna calls` to the Final drop; "flare bursts" and "lone frame drum" dropped from those lines. Not yet listened to. Fallback if the instruments do not work: the liked test 2 take.
- 2026-12-13: two takes, "Kuyaş test 4". User asked for şelpe and a more elegant, modern composition, **not** türkü-style or electro-bağlama riffs. Zurna left out. Style: `elegant modern composition` and `acoustic baglama played in selpe fingerstyle tapping, percussive string slaps and ringing harmonics, flowing polyrhythmic arpeggios with space between phrases, clean natural string tone` in place of the saz riff and zurna. Exclude adds: `turku, folk song, electro saz, distorted saz, saz rock riffs, halay, arabesque, zurna`. Not yet listened to.

## Later

- **Suno Custom Model** (Pro): at least 6 own tracks. Start only with good ones; whether downloaded Suno songs are accepted is unconfirmed.
- **ACE-Step 1.5** (local, MIT): LoRA training on the 6 GB card is unconfirmed.
- Other 11 course videos (the bass line one first) are not transcribed.
- Turkic prompts, Erlik's included, have not been read yet.

## Tools (outside the repo, `D:\Tools\whisper`)

`venv/Scripts/python` with `transcribe.py <video>` (output in `transcripts/`), `groove.py <bpm> <wav>`, `compare.py <out.csv>` (the table above).
