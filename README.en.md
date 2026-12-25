# Do Assobio ao Lançamento

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

![Do Assobio ao Lançamento](guia/assets/banner-en.jpg)

[Guide](https://inematds.github.io/musica-com-ia/guia/en/)

🎬 Video (in Portuguese): https://www.youtube.com/watch?v=M9lFX5_Y_hk

You made the track. Which documents and disclosures are still missing?

[Build from scratch with the PLAYBOOK](PLAYBOOK.md) · [Policies and steps from official sources](docs/POLITICAS.md)

## What this kit does

Check a JSON manifest and the structure of a PCM WAV file you provide, all locally. The kit uses Python 3.10+ and the standard library, with no external dependencies, network access, credentials, or audio playback.

## Instructions for an AI

“Read README, PLAYBOOK, and checar.py. Run the local tests. Review my manifest as text, flag gaps, and distinguish declared facts from verified evidence. Do not generate, play, modify, or reproduce audio. Do not connect to services, use APIs, or publish. Do not make determinations about rights.”

## How much it costs

The guide and the kit are free, and the checker runs on your computer without using any AI. You only pay for the music tool, AI chat, or distributor you choose. On Suno, commercial use requires downloading on a paid plan. Check the price on the official website.

- **🧠 AI:** If you want, the AI in your subscription can read the form and point out gaps. Creating or editing the track on the music site uses up your account's limit there.
- **⚙️ Software, no AI:** The checker reviews the form, the supporting documents, and the WAV file on your computer. All you need is Python, with no internet and no key.

## What's in the kit

- `checar.py` — read-only CLI in Portuguese.
- `exemplos/ficha.json` — fictional manifest with deliberately unresolved items. No track or supporting documents are included.
- `tests/test_checar.py` — tests that create temporary silence only while they run.
- `docs/POLITICAS.md` — dated policy table and steps based on official pages, in Portuguese.
- `PLAYBOOK.md` — self-contained instructions in Portuguese for rebuilding the kit from an empty folder.

Three ways to use the project are available through the guide’s roadmap, the implementation playbook, and the local kit.

## Technical setup

Use Python 3.10 or later. Run these commands from the kit folder.

```bash
python3 --version
python3 -m unittest discover -s tests -v
python3 checar.py exemplos/ficha.json
```

The last command exits with code 1 because the example is for demonstration and its documents and WAV file do not exist.

## The process from start to finish

1. 🧠 Read the policies and gather your documents. Run `cat docs/POLITICAS.md`.
2. 🧠 Copy the manifest with `cp exemplos/ficha.json minha-ficha.json`. Enter your own details and paths. Set `demonstrativo: false` only in a real manifest.
3. ⚙️ Run `python3 checar.py minha-ficha.json` to check the manifest.
4. 🧠 Review the documents and content using the human review section shown in the command output. Rerun the same command after correcting the manifest.
5. 🧠 Use the official pages to decide your next steps. The kit has no publishing command.

## Manifest requirements and limits

Every field in the example is required. Unknown fields are rejected. Strings must be nonempty, boolean fields must contain actual booleans, and the duration must be a finite positive number. Dates use YYYY-MM-DD. The download date cannot precede the creation date. Paths are relative to the manifest, and absolute paths are also accepted. Duplicate JSON keys, NaN, and Infinity are rejected.

`ia.nivel` accepts `nenhuma`, `assistida`, or `gerada`. `componentes` is a list of strings and may be empty only for `nenhuma`. `descricao` describes what was actually done. The script checks structural consistency. A person must resolve contradictions in the meaning of the text. `procedencia.origem` accepts `propria`, `remix_proprio`, `remix_terceiro`, or `dominio_publico`. `licenca.uso` accepts `comercial` or `pessoal`. The remaining strings record facts and decisions supplied by the responsible person. Documents must exist and contain at least one byte. The script does not verify their contents, authenticity, or sufficiency.

| Automated checks | Required human review |
|---|---|
| Fields, types, allowed values, dates, and whether documents are present | Accuracy of editorial information, identity, credits, and permissions |
| Consistency between the declared AI level and components | Meaning of the AI description and what was actually done |
| Plan details are recorded. Commercial Suno use is flagged if there was no paid plan at the time of download or if the track is a third-party remix | Interpretation of terms, chain of rights, exceptions, and the applicable license |
| RIFF structure, chunks, rates, alignment, and size | Sound quality, content, authorship, and technical suitability for each destination |
| Duration calculated from the byte count with a maximum tolerance of 0.1 s or 1% | Final platform acceptance and the decision to publish |

Supported WAV files use classic RIFF, integer PCM, a 16-byte `fmt` chunk, mono or stereo, 8/16/24/32 bits, and sample rates of 8–384 kHz. Extensible, RF64, floating-point, and compressed formats are outside the kit’s scope. A rejected file may still be valid elsewhere. The displayed metadata comes from technical header fields. Editorial tags are outside the check. The program verifies lengths without reading samples, so changes to the audio content can pass if they preserve the structure. The program does not measure volume, detect AI or plagiarism, or verify rights.

Under `destinos`, include only the applicable destinations and at least one entry. Use `spotify` for Spotify through any distributor and add `distrokid` when you deliver through DistroKid. Use `youtube_studio` for YouTube Studio. A written entry alone does not establish that an action took place. The script rejects common phrases that indicate unresolved items. The meaning of the text requires human review.

Exit code **0** means the automated manifest checks found no outstanding issues. Code **1** indicates issues with fields, documents, or the WAV file. Code **2** indicates invalid JSON input, an invalid manifest file, or incorrect CLI usage. Code 0 never implies platform approval, a license interpretation, or actual verification of rights.

## Official references

The [December 24, 2026 policy table](docs/POLITICAS.md) brings together official links from Suno, Google, OpenAI, Spotify, YouTube, and DistroKid. The official pages were consulted. Generation and uploads were not tested.
