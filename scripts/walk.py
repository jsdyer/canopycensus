"""Generate a printable, progressively enhanced Langley field card."""
from html import escape

from langley import TRAILS, TREES

TRAILGLASS = "https://coolcode.ca/trailglass/?region=langley&segment=362&name=Fort+to+Fort+Trail#map-title"
TOUR = "https://web-docs.tol.ca/docs/neighbourhood-nature-tour.pdf"
LICENCE = "https://www.tol.ca/connect/freedom-of-information-and-data-use/open-data-licence"


def walk_card(data, clues):
    bands = data["bands"]
    groups = data["groups"]
    if not bands or bands != sorted(set(bands)) or bands[0] <= 0 or not groups or not clues:
        raise ValueError("Review the walk configuration")
    for row in groups:
        values = row["counts"]
        if len(values) != len(bands) or values != sorted(values) or values[0] < 0:
            raise ValueError("Expected cumulative counts for every distance")
    if len({c["name"] for c in clues}) != len(clues):
        raise ValueError("Repeated clue")
    counts = [sum(g["counts"][i] for g in groups) for i in range(len(bands))]
    options = ''.join(f'<option value="{i}" data-count="{counts[i]}">{band} m</option>'
                      for i, band in reversed(list(enumerate(bands))))
    cards = ''
    for clue in clues:
        subset = [g for g in groups if g["label"].startswith(clue["prefix"])]
        if not subset or not clue["prefix"].strip() or not clue["source"].startswith("https://"):
            raise ValueError("Every clue needs a source and matching record")
        values = [sum(g["counts"][i] for g in subset) for i in range(len(bands))]
        cards += f'''<article class="walk-clue" data-counts="{' '.join(map(str, values))}">
          <label><input type="checkbox" autocomplete="off">{escape(clue['name'])}</label>
          <p>{escape(clue['clue'])}</p>
          <small><span>{values[-1]} nearby record{'s' if values[-1] != 1 else ''}</span> · <a href="{escape(clue['source'])}">Clue source ↗</a></small>
        </article>'''
    headings = ''.join(f'<th scope="col">{band} m</th>' for band in bands)
    rows = ''.join('<tr><th scope="row">'+escape(row["label"])+'</th>' +
                   ''.join(f'<td>{n}</td>' for n in row["counts"])+'</tr>' for row in groups)
    return f'''<section class="panel walk-panel">
    <div class="walk-head"><div><h2>What can you spot from the trail?</h2>
    <p>Fort Langley, B.C. · {data["metres"]} m mapped · Township records checked {escape(data["checked"])}</p></div>
    <a class="walk-map" href="{escape(TRAILGLASS)}">Open segment 362 in Trailglass ↗</a></div>
    <p>Follow the signed public trail only. Check closures before you go and respect private property.
    A mapped tree can be out of sight or on land you cannot enter. Leave plants as you find them.</p>
    <div class="walk-controls">
    <label hidden id="walk-distance">Count records within
    <select id="walk-band">{options}</select></label>
    <p id="walk-total" role="status">{counts[-1]} municipal records within {bands[-1]} m of the mapped line</p>
    <button type="button" id="walk-print" hidden>Print card</button></div>
    <div class="walk-grid">{cards}</div>
    <div class="walk-controls"><strong id="walk-score" role="status">Tick possible sightings</strong>
    <button type="button" id="walk-reset" hidden>Clear ticks</button></div>
    <p>Use these clues as starting points. A tick records a possible sighting, without confirming a species
    or matching a specific inventory record. Ticks stay on this page. No location is requested.</p>
    </section>
    <section class="panel walk-data"><h2>Which names appear nearby?</h2>
    <p>Each column counts all inventory records within that distance of this segment, including its ends.
    The columns overlap. Compare them side by side to see which names appear farther out.</p>
    <table><thead><tr><th scope="col">Township label</th>{headings}</tr></thead><tbody>{rows}</tbody>
    <tfoot><tr><th scope="row">All records</th>{''.join(f'<td>{n}</td>' for n in counts)}</tr></tfoot></table></section>'''


def walk_sources(data):
    return f'''<section class="sources"><h2>Sources and coverage</h2>
    <p>On {escape(data["checked"])}, the Township of Langley’s <a href="{TREES}">Tree Inventory</a>
    contained {data["total"]:,} records across the Township, including {data["heritage"]:,} labelled
    “Heritage Tree”. Those totals cover the entire layer. The monthly four-city comparison is separate.</p>
    <p>The <a href="{TOUR}">Township’s neighbourhood nature tour (PDF)</a> includes the Fort-to-Fort Trail at stop 3.
    This walk uses one section of that trail, <a href="{TRAILS}">Township Trails</a> record 362.
    Approximate straight-line distances run from each inventory point to the nearest spot on the mapped line.
    The checklist groups related labels, including multiple spruce entries.
    The inventory can omit trees and can include outdated positions or names. It gives no assurance of public access.</p>
    <p>Contains information licensed under the <a href="{LICENCE}">Open Government License – Township of Langley</a>.</p>
    <p><a href="../">Search the four city inventories</a></p></section>'''
