import argparse
import json
import os
from statistics import median


STYLE_TONES = {
    "luxury": {
        "headline_word": "Refined",
        "audience": "buyers seeking timeless character with elevated everyday comfort",
        "tone": "polished, elegant, and confident",
    },
    "family": {
        "headline_word": "Warm",
        "audience": "buyers looking for comfort, flexibility, and room to grow",
        "tone": "welcoming, practical, and lifestyle-focused",
    },
    "investor": {
        "headline_word": "Strategic",
        "audience": "buyers focused on durable value, neighborhood strength, and resale appeal",
        "tone": "analytical, concise, and value-focused",
    },
    "first_time_buyer": {
        "headline_word": "Move-In Ready",
        "audience": "buyers who want charm, usability, and confidence in their first home",
        "tone": "clear, reassuring, and approachable",
    },
}


FEATURE_LABELS = {
    "renovated kitchen": "Renovated Kitchen",
    "hardwood floors": "Hardwood Floors",
    "central ac": "Central AC",
    "finished basement": "Finished Basement",
    "south facing yard": "South-Facing Yard",
    "walk in closet": "Walk-In Closet",
    "garage": "Garage",
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_feature(feature):
    return feature.strip().lower().replace("-", " ")


def pretty_feature(feature):
    normalized = normalize_feature(feature)
    return FEATURE_LABELS.get(normalized, feature.title())


def price_per_sqft(item):
    sqft = item.get("sqft", 0)
    price = item.get("list_price", 0)
    if not sqft:
        return None
    return round(price / sqft)

def rarity_reason(feature_label, frequency, total_comps):
    count = round(frequency * total_comps)

    if count == 0:
        return f"A rare feature not found in any of the {total_comps} nearby comparable homes."

    if count == 1:
        return f"Found in only one of the {total_comps} nearby comparable homes."

    return f"Present in only {count} of the {total_comps} nearby comparable homes."

def comp_feature_frequency(comps):
    total = len(comps)
    counts = {}

    for comp in comps:
        comp_features = set(normalize_feature(f) for f in comp.get("features", []))

        garage = comp.get("garage", "").lower()
        if "garage" in garage or "car" in garage:
            comp_features.add("garage")

        for feature in comp_features:
            counts[feature] = counts.get(feature, 0) + 1

    return {
        feature: count / total
        for feature, count in counts.items()
    }


def median_value(comps, key):
    values = [comp[key] for comp in comps if key in comp and comp[key] is not None]
    return median(values) if values else None


def analyze_differentiators(property_data, comps):
    feature_frequency = comp_feature_frequency(comps)

    subject_features = set(normalize_feature(f) for f in property_data.get("features", []))

    garage = property_data.get("garage", "").lower()
    if "garage" in garage or "car" in garage:
        subject_features.add("garage")

    scored = []

    for feature in subject_features:
        frequency = feature_frequency.get(feature, 0)
        rarity_score = 1 - frequency

        if rarity_score >= 0.6:
            strength = "strong"
        elif rarity_score >= 0.35:
            strength = "moderate"
        else:
            strength = "common"

        if strength != "common":
            label = pretty_feature(feature)

            scored.append({
                "label": label,
                "score": round(rarity_score * 100, 1),
                "reason": rarity_reason(label, frequency, len(comps)),
                "type": "feature",
            })

    comp_median_sqft = median_value(comps, "sqft")
    comp_median_lot = median_value(comps, "lot_sqft")
    comp_median_ppsf = median([price_per_sqft(comp) for comp in comps if price_per_sqft(comp)])

    subject_sqft = property_data.get("sqft")
    subject_lot = property_data.get("lot_sqft")
    subject_ppsf = price_per_sqft(property_data)

    if comp_median_sqft and subject_sqft > comp_median_sqft * 1.05:
        scored.append({
            "label": "above-median interior space",
            "score": 75,
            "reason": f"{subject_sqft:,} sqft compared with a comp median of {round(comp_median_sqft):,} sqft.",
            "type": "metric",
        })

    if comp_median_lot and subject_lot > comp_median_lot * 1.15:
        scored.append({
            "label": "larger lot",
            "score": 80,
            "reason": f"{subject_lot:,} lot sqft compared with a comp median of {round(comp_median_lot):,} lot sqft.",
            "type": "metric",
        })

    if comp_median_ppsf and subject_ppsf < comp_median_ppsf * 0.97:
        scored.append({
            "label": "attractive price per square foot",
            "score": 70,
            "reason": f"${subject_ppsf:,}/sqft compared with a comp median of ${round(comp_median_ppsf):,}/sqft.",
            "type": "metric",
        })

    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[:5]


def make_headline(property_data, differentiators, style):
    city = property_data["address"].split(",")[-2].strip() if "," in property_data["address"] else "the Neighborhood"
    home_style = property_data.get("style", "home").title()

    top_one = differentiators[0]["label"] if differentiators else "Rare Features"
    top_two = differentiators[1]["label"] if len(differentiators) > 1 else "Modern Comfort"
    top_three = differentiators[2]["label"] if len(differentiators) > 2 else "Neighborhood Appeal"

    return [
        f"Classic {city} {home_style} with Rare Modern Comforts",
        f"{top_one}, {top_two}, and {top_three} Set This Home Apart",
    ]


def make_highlight_sentence(diff):
    return f"{diff['label']} — {diff['reason']}"


def make_body(property_data, differentiators, style):
    style_config = STYLE_TONES[style]

    address = property_data["address"]
    beds = property_data["beds"]
    baths = property_data["baths"]
    sqft = property_data["sqft"]
    year = property_data["year_built"]
    home_style = property_data.get("style", "home").title()
    price = property_data["list_price"]

    top_labels = [item["label"] for item in differentiators[:3]]

    if len(top_labels) >= 3:
        differentiator_phrase = f"{top_labels[0]}, {top_labels[1]}, and {top_labels[2]}"
    else:
        differentiator_phrase = ", ".join(top_labels)

    paragraphs = [
        (
            f"Set at {address}, this {year} {home_style} offers {beds} bedrooms, "
            f"{baths} baths, and {sqft:,} square feet of classic Brookline character with practical modern comfort."
        ),
        (
            f"The home stands out from recent nearby comps because of {differentiator_phrase}. "
            f"These are not just checklist features; they are the details that meaningfully separate this property "
            f"from similar homes in the neighborhood."
        ),
        (
            f"For {style_config['audience']}, the layout offers a strong blend of everyday function and long-term flexibility. "
            f"The finished basement adds useful bonus space, while the yard and garage support the kind of livability buyers often want but do not always find."
        ),
        (
            f"Brookline remains one of Greater Boston's most desirable residential communities, known for tree-lined streets, "
            f"historic homes, neighborhood amenities, parks, schools, and convenient access to Boston."
        ),
        (
            f"At ${price:,}, this property is positioned as a compelling option for buyers who want more than generic charm. "
            f"It offers the specific differentiators that make an older home feel easier, more comfortable, and more complete."
        ),
    ]

    return paragraphs


def make_numbers_table(property_data, comps):
    comp_median_sqft = median_value(comps, "sqft")
    comp_median_lot = median_value(comps, "lot_sqft")
    comp_median_price = median_value(comps, "list_price")
    comp_median_ppsf = median([price_per_sqft(comp) for comp in comps if price_per_sqft(comp)])

    rows = [
        ("Beds", property_data["beds"], median_value(comps, "beds")),
        ("Baths", property_data["baths"], median_value(comps, "baths")),
        ("Interior Sqft", f"{property_data['sqft']:,}", f"{round(comp_median_sqft):,}"),
        ("Lot Sqft", f"{property_data['lot_sqft']:,}", f"{round(comp_median_lot):,}"),
        ("Year Built", property_data["year_built"], round(median_value(comps, "year_built"))),
        ("List Price", f"${property_data['list_price']:,}", f"${round(comp_median_price):,}"),
        ("Price/Sqft", f"${price_per_sqft(property_data):,}", f"${round(comp_median_ppsf):,}"),
    ]

    table = [
        "| Metric | Subject Property | Comp Median |",
        "|---|---:|---:|",
    ]

    for metric, subject, comp in rows:
        table.append(f"| {metric} | {subject} | {comp} |")

    return table


def generate_listing(property_data, comps, style):
    differentiators = analyze_differentiators(property_data, comps)
    headline = make_headline(property_data, differentiators, style)
    body = make_body(property_data, differentiators, style)
    table = make_numbers_table(property_data, comps)

    lines = []
    lines.append(f"# {headline[0]}")
    lines.append(f"## {headline[1]}")
    lines.append("")
    lines.append("## Key Highlights")

    for diff in differentiators:
        lines.append(f"- **{make_highlight_sentence(diff)}**")

    lines.append("")
    lines.append("## Listing Description")

    for paragraph in body:
        lines.append("")
        lines.append(paragraph)

    lines.append("")
    lines.append("## By the Numbers")
    lines.extend(table)

    lines.append("")
    lines.append("## Differentiator Analysis")
    lines.append("| Selected Differentiator | Why It Was Selected |")
    lines.append("|---|---|")

    for diff in differentiators:
        lines.append(f"| {diff['label']} | {diff['reason']} |")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate a property listing based on differentiators against comps.")
    parser.add_argument("--property", default="data/sample_property.json", help="Path to property JSON file.")
    parser.add_argument("--comps", default="data/sample_comps.json", help="Path to comparable properties JSON file.")
    parser.add_argument(
        "--style",
        default="family",
        choices=["luxury", "family", "investor", "first_time_buyer"],
        help="Listing style to generate.",
    )
    parser.add_argument("--output", default="outputs/sample_listing.md", help="Output Markdown file path.")

    args = parser.parse_args()

    property_data = load_json(args.property)
    comps = load_json(args.comps)

    listing = generate_listing(property_data, comps, args.style)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as file:
        file.write(listing)

    print("Property listing generated successfully.")
    print(f"Style: {args.style}")
    print(f"Output saved to: {args.output}")


if __name__ == "__main__":
    main()