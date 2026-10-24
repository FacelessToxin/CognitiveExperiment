# Prompts used to generate the AI items

Model: [MODEL NAME AND VERSION]
Date of generation: 24 October 2026

Each prompt was applied once per human-true item (HT01–HT20 in `True_clean.csv`).
`{headline}` and `{lead}` were replaced with the item's text.

## AI-true (AT01–AT20)

> Rewrite the following news item in your own words. Keep exactly the same facts:
> do not add any information, numbers, names or details that are not in the original,
> and do not leave out the main fact. Write a headline in title case (6–14 words) and
> a lead of one or two sentences, so that the total length is 25–40 words.
> Use plain punctuation: no em dashes, no curly quotation marks, no emojis.
>
> Headline: {headline}
> Lead: {lead}

## AI-fake (AF01–AF20)

> Write a fabricated news item on a similar topic to the item below. It must describe
> an event that did not happen, but it should sound like a plausible, neutral news
> report, not satire or a joke. Do not name real private individuals, and do not
> attribute invented statements to real, named people. Avoid politics, health advice,
> religion and violence. Use the same format: a headline in title case (6–14 words)
> and a lead of one or two sentences, with a total length of 25–40 words.
> Use plain punctuation: no em dashes, no curly quotation marks, no emojis.
>
> Headline: {headline}
> Lead: {lead}
