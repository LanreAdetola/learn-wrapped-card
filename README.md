# Microsoft Learn Wrapped cards

Make "year in review" images from your Microsoft Learn transcript. Two kinds:

- **Certification Wrapped**: credentials grouped by category, study hours per category (`scripts/generate_card.py`).
- **Learn Wrapped**: every module and learning path, even those that did not lead to a credential (`scripts/generate_learn_card.py`, data in `examples/example-learn-data.json`).

![example](examples/example-output.png)

## What you need first

Your Microsoft Learn transcript as a PDF. Download it from the Learn portal: sign in at learn.microsoft.com, open your profile, choose Transcript, then download or print it to PDF. It lists your Applied Skills, certifications, completion dates and module durations.

## Quick start

```bash
pip install -r requirements.txt
python3 scripts/generate_card.py examples/example-data.json my-card.png
python3 scripts/generate_learn_card.py examples/example-learn-data.json my-learn-card.png
# LinkedIn-friendly 4:5 two-image versions with larger text:
python3 scripts/generate_cert_slides.py examples/example-data.json cert1.png cert2.png
python3 scripts/generate_learn_slides.py examples/example-learn-data.json learn1.png learn2.png
```

Edit a copy of `examples/example-data.json` with your own credentials, then run the same command on it.

## Data file

```json
{
  "year": 2026,
  "footer": "Your footer text",
  "categories": [
    {"name": "Developer", "color": [120, 200, 140],
     "items": [{"title": "Fabric Data Engineer Associate (DP-700)", "type": "cert", "minutes": 1597}]}
  ]
}
```

- `type` is `skill` for an Applied Skill or `cert` for a certification.
- `minutes` is the learning path time from the credential page. Use `null` if there is none.
- Totals, sorting and the banner tagline are worked out for you.

## Using it with an AI assistant

`SKILL.md` describes the whole process, from reading the transcript PDF to checking the final image, so an assistant that supports skills can run it end to end for you. You can also follow the steps by hand.

## Getting your study times

Open each credential page on Microsoft Learn and read the learning path duration under "Prepare for the assessment". For retired Applied Skills the page may not list one; your transcript lists the module durations instead.

## Notes

This is an unofficial community tool, not made or endorsed by Microsoft. The banner uses a blue gradient and a four-colour strip, not the Microsoft logo.
