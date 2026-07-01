# Property Listing Generator

A Python tool that generates compelling real estate listing descriptions by analyzing comparable nearby properties and identifying the features that truly differentiate a home.

Instead of simply repeating every property feature, the generator compares the subject property against recent neighborhood comparables and highlights the characteristics that are uncommon or uniquely valuable.

## Features

- Compares the subject property against nearby comparable properties to identify meaningful differentiators instead of listing every feature
- Loads structured property and comparable property data from JSON
- Identifies differentiating features based on nearby comps
- Supports multiple listing styles:
  - Luxury
  - Family
  - Investor
  - First-Time Buyer
- Generates:
  - Two-line headline
  - Key highlights
  - Multi-paragraph listing description
  - By-the-numbers comparison table
  - Differentiator analysis summary
- Exports the listing as Markdown

## Project Structure

```
property-listing-generator/
│
├── data/
│   ├── sample_property.json
│   └── sample_comps.json
├── outputs/
├── listing_generator.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Usage

Generate a family-focused listing:

```bash
python listing_generator.py --style family
```

Generate a luxury listing:

```bash
python listing_generator.py --style luxury
```

Generate an investor listing:

```bash
python listing_generator.py --style investor
```

Generate a first-time buyer listing:

```bash
python listing_generator.py --style first_time_buyer
```

## Output

The generated Markdown listing includes:

- Two-line headline
- 3–5 key highlights
- 4–6 paragraph listing description
- By-the-numbers comparison table
- Differentiator analysis showing why each highlighted feature was selected

Example output:

```
outputs/sample_listing.md
```