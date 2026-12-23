"""French-language Montréal maple explorer from the same checked city snapshot."""
from collections import Counter
from html import escape
from view import genus_matches

PATH = 'results/montreal-maple-trees/fr/'
ENGLISH = 'results/montreal-maple-trees/'
TITLE = 'Les érables recensés à Montréal'
DESCRIPTION = 'Explorez les érables du fichier consolidé des arbres publics de Montréal par lieu, essence et arrondissement.'
DATASET = 'https://www.donneesquebec.ca/recherche/dataset/vmtl-arbres'
MONTHS = ('janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre')


def number(n):
    return f'{n:,}'.replace(',', '\u00a0')


def percent(n, total):
    return f'{(100*n/total if total else 0):.1f}'.replace('.', ',') + '\u00a0%'


def day(value):
    y,m,d = map(int,value.split('-'))
    return f'{d} {MONTHS[m-1]} {y}'


def place(value):
    return {'Street unreported':'Lieu non renseigné','Area unreported':'Arrondissement non renseigné'}.get(value,value)


def maple_groups(data):
    rows = []
    inventory, maples = Counter(), Counter()
    dated = 0
    for a,s,t,n,k,lo,hi,*_ in data['rows']:
        area, location, species = data['areas'][a], data['streets'][s], data['species'][t]
        inventory[area] += n
        if not genus_matches(species[1], 'Acer'):
            continue
        maples[area] += n
        dated += k
        years = f'{lo if lo == hi else f"{lo}–{hi}"} ({number(k)} datés)' if k else 'Non renseignées'
        rows.append((n, place(location), species[2] or species[1] or 'Essence non précisée', species[1], place(area), years))
    rows.sort(key=lambda r:(-r[0],r[1],r[2]))
    return rows, inventory, maples, dated


def content(data, info):
    rows, inventory, maples, dated = maple_groups(data)
    total = sum(inventory.values())
    count = sum(maples.values())
    if info['count'] != total or not rows:
        raise ValueError('Inconsistent Montréal maple inventory')
    summary = f'{number(count)} érables recensés ({percent(count,total)} des {number(total)} fiches de l’inventaire consolidé). {number(dated)} fiches comportent une année de plantation exploitable.'
    options = ''.join(f'<option value="{escape(a,quote=True)}">{escape(place(a))}</option>' for a in sorted(inventory))
    sample = ''.join(f'<tr><td>{escape(location)}</td><td>{escape(name)}<i>{escape(scientific)}</i></td>'
                     f'<td>{escape(area)}</td><td>{number(n)}</td><td>{escape(years)}</td></tr>' for n,location,name,scientific,area,years in rows[:12])
    boroughs = ''.join(f'<tr><th scope="row">{escape(place(area))}</th><td>{number(maples[area])}</td><td>{number(n)}</td>'
                       f'<td>{percent(maples[area],n)}</td></tr>'
                       for area,n in sorted(inventory.items(), key=lambda item:(-maples[item[0]],item[0])))
    table = ('<div class="table-scroll" tabindex="0" aria-label="Résultats par lieu"><table><thead><tr>'
             '<th scope="col">Lieu indiqué</th><th scope="col">Essence</th><th scope="col">Arrondissement</th>'
             '<th scope="col">Arbres recensés</th><th scope="col">Années de plantation</th></tr></thead>'
             f'<tbody id="records">{sample}</tbody></table></div>')
    return (f'<section class="panel" aria-labelledby="lookup-title"><div class="lookup"><div class="search-title"><h2 id="lookup-title">Rechercher les érables</h2>'
            '<button type="button" id="reset" hidden>Effacer les filtres</button></div>'
            '<form id="search" class="montreal-search"><label>Rue, parc ou essence<input id="q" name="q" type="search" placeholder="Ex. : La Fontaine, érable argenté"></label>'
            f'<label>Arrondissement<select id="extra" name="area"><option value="">Tous les arrondissements</option>{options}</select></label>'
            '<button type="submit">Rechercher</button></form></div>'
            f'<p id="summary" aria-live="polite">{escape(summary)}</p>'
            '<p class="record-note">Chaque ligne regroupe les fiches d’arbres d’une même essence, au même lieu indiqué et dans le même arrondissement. Le lieu est le nom de rue, ou, à défaut, le nom de parc lorsque celui-ci est renseigné. Le nombre n’est pas un total de parcs ou de rues.</p>'
            f'{table}<p id="fr-status" role="status" hidden></p><div id="paging" hidden>'
            '<button type="button" id="prev">Précédent</button><span id="range"></span><button type="button" id="next">Suivant</button></div>'
            '<noscript><p>Les 12 groupes les plus nombreux sont affichés. Activez JavaScript pour rechercher dans toutes les fiches agrégées.</p></noscript></section>'
            '<section class="panel borough-panel"><h2>Comparer les arrondissements</h2>'
            '<p>La part correspond au nombre de fiches d’érables divisé par le nombre de fiches de tous les arbres du même arrondissement dans ce fichier. Elle ne mesure pas la couverture arborée.</p>'
            '<div class="table-scroll" tabindex="0" aria-label="Comparaison par arrondissement"><table class="borough-table"><thead><tr><th scope="col">Arrondissement</th>'
            '<th scope="col">Érables recensés</th><th scope="col">Toutes les fiches</th><th scope="col">Part des érables</th></tr></thead><tbody>'
            f'{boroughs}</tbody></table></div></section>'
            '<section class="panel"><h2>À quoi sert cet outil?</h2><p>Repérer les essences recensées près d’une rue ou d’un parc, comparer la composition des inventaires des arrondissements et préparer une activité de découverte des arbres. Les résultats peuvent également servir à apprendre à lire des données municipales.</p>'
            '<p>La présence d’une fiche ne garantit pas que l’arbre est toujours sur place. L’outil ne mesure ni l’âge des arbres, ni la superficie de leur canopée, ni leur état actuel.</p></section>'
            f'<section class="sources" id="source-notes"><h2>Sources et couverture</h2><p>Source : Ville de Montréal, <a href="{DATASET}">Arbres publics sur le territoire de la Ville</a>, ressource « Inventaire arbres publics – Fichier consolidé (Arrondissements dans le système corporatif seulement) ».</p>'
            f'<p>Copie de travail consultée le {day(info["checked_at"])}. Les {number(total)} fiches proviennent du fichier consolidé; les fichiers d’arrondissements publiés séparément ne sont pas inclus. Certains arbres de parcs peuvent manquer et les localisations peuvent être approximatives ou désuètes.</p>'
            '<p>Les érables sont sélectionnés par le genre botanique exact <i>Acer</i> dans le champ du nom scientifique, sans confondre les mots comportant « acer » avec ce genre.</p>'
            '<p>Les années affichées sont les années de plantation renseignées et exploitables, avec le nombre de fiches datées. Aucune année n’est déduite en cas de renseignement manquant. Les identifiants individuels et coordonnées ne sont pas repris; les fiches sont regroupées par essence et lieu.</p>'
            '<p>Adaptation et agrégation par CoolCode.ca, à partir de données sous <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">licence CC BY 4.0</a>. Les recherches se font dans votre navigateur.</p></section>')
